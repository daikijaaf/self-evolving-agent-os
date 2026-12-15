"""Real-data neural training + confidence calibration.

Connects the synthetic-proven vessel (modules/neural.py) to real labeled
data: chief register items (done/open) with label-weight features.
Features are numeric only; no titles/names leave the local DB. Only
anonymized aggregate metrics are ever reported.

Calibration: isotonic-bin mapping from stated confidence to observed
outcome rate. No outcome data -> raw score flagged uncalibrated.
"""
import math
import sqlite3

from modules.neural import MLP, LogisticRegression, metrics, ece

TOP_LABELS = ["decision-pending", "overdue-risk", "predicted-high-risk",
              "execution", "verification", "premise-check"]


def _check_unit(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) \
            or not math.isfinite(v) or not 0.0 <= v <= 1.0:
        raise ValueError("score must be finite in [0,1]")


class Calibrator:
    def __init__(self, bins=10):
        # bins=True silently meant 1 bin; bins<=0 crashed with
        # IndexError inside fit (docs/147).
        if isinstance(bins, bool) or not isinstance(bins, int) or bins < 1:
            raise ValueError("bins must be a positive int")
        self.bins = bins
        self.table = None
        self.n = 0

    def fit(self, scores, outcomes):
        if isinstance(self.bins, bool) or not isinstance(self.bins, int) \
                or self.bins < 1:
            raise ValueError("bins must be a positive int")
        # A failed refit must not leave the previous table claiming
        # calibrated: clear first, assign only on success.
        self.table, self.n = None, 0
        scores, outcomes = list(scores), list(outcomes)
        if len(scores) != len(outcomes) or not scores:
            raise ValueError("empty or mismatched calibration data")
        buckets = [[] for _ in range(self.bins)]
        for s, o in zip(scores, outcomes):
            _check_unit(s)
            # True == 1: a bool outcome is a malformed label, not data.
            if isinstance(o, bool) or o not in (0, 1):
                raise ValueError("outcomes must be 0/1")
            buckets[min(int(s * self.bins), self.bins - 1)].append(o)
        blocks = []
        for i, b in enumerate(buckets):
            if not b:
                continue
            blocks.append([i, i, sum(b), len(b)])
            while len(blocks) >= 2 and \
                    blocks[-2][2] / blocks[-2][3] > blocks[-1][2] / blocks[-1][3]:
                top = blocks.pop()
                blocks[-1][1], blocks[-1][2], blocks[-1][3] = \
                    top[1], blocks[-1][2] + top[2], blocks[-1][3] + top[3]
        self.table = [(lo / self.bins, (hi + 1) / self.bins, tot / cnt, cnt)
                      for lo, hi, tot, cnt in blocks]
        self.n = len(scores)
        return self

    def calibrate(self, score):
        _check_unit(score)
        if not self.table:
            return score, False
        for lo, hi, rate, _ in self.table:
            if lo <= score < hi or (score == 1.0 and hi == 1.0):
                return rate, True
        # No outcome data covers this score range. Nearest-block
        # extrapolation previously returned that block's rate flagged
        # calibrated (0.5 -> 0.0 from data only at 0.05/0.95): an
        # invented value wearing a calibrated label. Unmeasured
        # stays unmeasured: raw score, flag False (docs/147).
        return score, False


def load_register(db_path):
    """Numeric features + done label, ordered by creation (temporal)."""
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    items = con.execute(
        "SELECT id,status,needs_confirmation,due,created_at FROM items "
        "ORDER BY created_at,id").fetchall()
    label_w = {}
    for item_id, label, weight in con.execute(
            "SELECT item_id,label,weight FROM labels"):
        label_w.setdefault(item_id, {})[label] = \
            label_w.get(item_id, {}).get(label, 0.0) + weight
    pred = {}
    for item_id, score in con.execute(
            "SELECT item_id,score FROM predictions ORDER BY id"):
        pred.setdefault(item_id, []).append(score)
    con.close()
    X, y, ids = [], [], []
    for item_id, status, needs_conf, due, _created in items:
        lw = label_w.get(item_id, {})
        ps = pred.get(item_id, [])
        feats = [min(lw.get(l, 0.0), 3.0) / 3.0 for l in TOP_LABELS]
        feats += [float(needs_conf), 1.0 if due else 0.0,
                  min(len(lw), 5) / 5.0,
                  (sum(ps) / len(ps)) if ps else 0.0,
                  ps[-1] if ps else 0.0,
                  min(len(ps), 20) / 20.0]
        X.append(feats)
        y.append(1 if status == "done" else 0)
        ids.append(item_id)
    return X, y, ids


def _train(model, X, y, epochs=60, lr=0.05):
    for _ in range(epochs):
        for x, t in zip(X, y):
            model.step(x, t, lr=lr)
    return model


def run_real(db_path, test_frac=0.25, calib_frac=0.25, hidden=8, seed=42):
    """Temporal split: train | calibration | held-out test (disjoint)."""
    X, y, ids = load_register(db_path)
    n = len(X)
    n_test = max(1, int(n * test_frac))
    n_cal = max(1, int(n * calib_frac))
    n_train = n - n_test - n_cal
    if n_train < 10 or len(set(y[:n_train])) < 2:
        return {"status": "insufficient_data", "n": n,
                "train": n_train, "positive_total": sum(y)}
    Xtr, ytr = X[:n_train], y[:n_train]
    Xcal, ycal = X[n_train:n_train + n_cal], y[n_train:n_train + n_cal]
    Xte, yte = X[n_train + n_cal:], y[n_train + n_cal:]
    assert not (set(ids[:n_train]) & set(ids[n_train + n_cal:]))
    # regularized small net: selected on calibration slice, not test
    mlp = _train(MLP(len(X[0]), 4, seed=seed, l2=1e-2), Xtr, ytr,
                 epochs=20, lr=0.02)
    log = _train(LogisticRegression(len(X[0]), seed=seed), Xtr, ytr)
    cal = Calibrator().fit([mlp.predict(x) for x in Xcal], ycal)
    raw = [mlp.predict(x) for x in Xte]
    calibrated = [cal.calibrate(s)[0] for s in raw]
    majority = max(sum(yte), len(yte) - sum(yte)) / len(yte)
    return {
        "status": "ok", "n": n, "train": n_train, "calibration": n_cal,
        "test": len(yte), "positive_total": sum(y),
        "positive_test": sum(yte),
        "mlp": metrics(raw, yte),
        "logistic": metrics([log.predict(x) for x in Xte], yte),
        "majority_accuracy": round(majority, 4),
        "ece_before": round(ece(raw, yte), 4),
        "ece_after": round(ece(calibrated, yte), 4),
        "calibrated_metrics": metrics(calibrated, yte),
        "calibrator_n": cal.n,
    }


def apply_to_user_model(user_model, calibrator):
    """Hook: wrap observe() so stated confidence is calibrated first.

    Returns count of observations that will be flagged. Original observe
    is preserved; calibrated value replaces raw confidence, and the
    uncalibrated flag is recorded in the note when no outcome data.
    """
    original = user_model.observe

    def observe(user, attribute, value, *, confidence, window="yearly",
                layer="user_features", source="system", note="", ts=None):
        # owner corrections are ground truth, never calibrated down
        if source == "owner":
            return original(user, attribute, value, confidence=confidence,
                            window=window, layer=layer, source=source,
                            note=note, ts=ts)
        calibrated, was = calibrator.calibrate(confidence)
        if not was:
            note = (note + " [uncalibrated]").strip()
        return original(user, attribute, value, confidence=calibrated,
                        window=window, layer=layer, source=source,
                        note=note, ts=ts)

    user_model.observe = observe
    return user_model
