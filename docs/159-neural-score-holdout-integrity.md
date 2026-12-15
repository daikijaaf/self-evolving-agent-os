# Neural score/holdout integrity (v1.161.0)

Constant served: user (P00). modules/neural.py is the learned-
parameters vessel (MLP/logistic/GNN, frozen holdout, metrics);
neural_real (docs/146) and its calibrator (docs/147) were hardened,
this parent was not (last touched 2026-12-12). Proof hole closed:
unmeasured shapes scored perfect and the one-shot holdout could be
tampered with or reset, corrupting every "beats logistic on frozen
holdout" verdict and the real-data metrics built on metrics().
Gate hardening, recorded as detached accumulation under docs/87/88,
not phase-one progress. Inventory increment: none claimed.
Owner-time cost: zero; no queue addition.
Soul 81 / vessel 90 / proof 31 held. Update, not Evolution
(no unknown-task improvement measured).

## Measured before (2026-12-16 probe, this cycle)

- metrics([], []) = log_loss 0.0 / brier 0.0 / ece 0.0 (perfect on
  nothing); metrics([NaN], [1]), ([inf], [1]), ([2.0], [1]) and
  ([-1.0], [0]) all scored ~perfect (NaN through min/max clamps
  reads as the bound); metrics([1.0], [2]) log_loss -20.72;
  bool/str predictions scored; mismatched lengths crashed in ece
  after zip truncation elsewhere; ece bins=0 read 0.0, bins=True
  meant one bin; single-class auc read 0.5 (measured chance).
- frozen_split: n=1 gave an empty holdout, n=0 an empty split,
  y=NaN froze fine, duplicate ids raised AssertionError "leak"
  (asserts vanish under python -O). Fingerprint covered id/y/ts
  only: swapping x under a frozen label was undetectable.
- HoldoutVault never called split.check: flipping a holdout label
  after freezing scored log_loss ~0 under the frozen fingerprint;
  force="no" (truthy) bought the second peek; evaluations/
  contaminated were public and resettable to a clean peek.
- MLP.predict accepted NaN features and wrong-length x (zip
  truncation); input_dim=0 / hidden_dim=True constructed;
  train_model on empty train reported history [0.0, 0.0];
  BeliefGNN.train_epoch on unknown label ids returned loss 0.0,
  y=2 trained; NeuralVessel asserted_confidence=NaN predicted
  probability ~1.0 as "untrained-prior-blend".

## Premise attack

1. "Clamping makes scores safe." Fallen: clamp is exactly the
   inflation mechanism for NaN/inf/out-of-range (measured perfect
   scores above). Counterexample: metrics([NaN], [1]).
2. "The vault enforces the freeze." Fallen: it never checked the
   fingerprint, force was truthiness, counters were public.
3. "0.5 is the honest single-class AUC." Fallen as stated: 0.5 is
   also a measured chance-level result; undefined must read
   unmeasured (None in metrics, raise in auc()).
4. "Hardening raises proof." Fallen: no unknown-task, calibration
   or field measurement changed; proof 31 held, detached cap
   applies. EmbeddingTable/cosine/nearest degenerate shapes and
   id respellings (case/zero-width duplicates) stay undecided,
   a different parent for a later cycle.

Competition: coerce (clamp/drop NaN rows, coerce bool/str) vs raise
vs safest verdict. Raise won for score/split/train inputs
(docs/132/147 pattern: dropping rows hides a broken pipeline behind
an honest-looking n); safest verdict only for single-class AUC
inside metrics() (None), so neural_real reporting survives a
single-class test slice without claiming chance.

## Labeled thought data (input -> required label)

- metrics([], []) / NaN / inf / p=2 / y=2 / bool / str -> refuse
- metrics single-class -> auc None; auc() single-class -> refuse
- frozen_split n<2 / duplicate ids / y=NaN -> refuse
- vault tampered label or x, force="no", counter reset -> refuse
- MLP predict NaN/wrong-length x, empty train, unknown GNN
  labels, asserted_confidence=NaN -> refuse

## Change

modules/neural.py: one _finite/_unit/_positive_int/_vector guard
family; _sigmoid/_tanh refuse non-finite (root of the NaN-to-1.0
path). Metrics family validates equal-length non-empty unit
preds/ys, ece bins positive int. frozen_split requires >=2
examples, unique ids, finite unit y/asserted, consistent x dim,
both sides non-empty; fingerprint covers x/asserted; check()
raises ValueError. HoldoutVault verifies rows+fingerprint at
construction and every evaluate, force is exact-bool, counters
are read-only properties. MLP/logistic/GNN validate dims, l2,
lr/momentum, feature vectors and labels; train_model refuses
empty train / non-positive epochs and pre-validates examples;
NeuralVessel validates asserted confidence and numeric counts.

Backtest: normal shapes unchanged (known metric values, synthetic
and backtest-style experiments, graph experiment, vessel prior/
trained basis, neural_real calibrator suite; full module suite).
Callers: tests + neural_real metrics/ece (grep measured).
Falsifier: any probe above still scores/peeks, or a normal shape
changes, rolls this back.
