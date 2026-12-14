import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proof_remaining import (claim_allowed, short_prediction_ok, calibration_bins,
                             link_hit_rate, queue_completeness, happiness_proxy)

def test_proxy_forbidden():
    assert not claim_allowed("human_labels", "proxy", 1000)["allowed"]
    assert claim_allowed("human_labels", "human_gold", 100)["allowed"]
    assert not claim_allowed("calibration", "synthetic", 100000)["allowed"]

def test_short_prediction():
    assert short_prediction_ok(7, True) and not short_prediction_ok(30, True)
    assert not short_prediction_ok(3, False)

def test_calibration_empty_is_none():
    assert calibration_bins([])["brier"] is None
    r = calibration_bins([(0.9, 1), (0.1, 0)])
    assert r["n"] == 2 and r["brier"] == 0.01

def test_link_unidentifiable():
    assert link_hit_rate(0, 11) is None
    assert link_hit_rate(8, 2) == 0.8

def test_queue_and_happiness():
    assert queue_completeness(83, 68, 65) == {"due_complete": 0.1807, "source_complete": 0.2169}
    assert happiness_proxy(0) is None

def test_one_claim_definition():
    # docs/118: this module re-exports proxy_labels.claim_allowed; the
    # looser copy allowed respelled metrics and n=NaN/True/inf.
    import math
    import proof_remaining, proxy_labels
    assert proof_remaining.claim_allowed is proxy_labels.claim_allowed
    assert not claim_allowed("Human-Labels", "proxy", 1000)["allowed"]
    assert not claim_allowed("human_gold", "proxy", 1000)["allowed"]
    for n in (math.nan, True, 0.5, math.inf):
        assert not claim_allowed("extraction", "human_gold", n)["allowed"], n

def test_invalid_shapes_unmeasured():
    import math
    assert not short_prediction_ok(True, True)
    assert not short_prediction_ok(3, "no")
    assert not short_prediction_ok(math.nan, True)
    for pairs in ([(2, 2)], [(math.nan, 1)], [(-1, 0)], [(True, True)],
                  [(0.5, 0.5)]):
        try:
            calibration_bins(pairs)
            raise AssertionError(pairs)
        except ValueError:
            pass
    assert link_hit_rate(-5, 10) is None
    assert link_hit_rate(10, -5) is None
    assert link_hit_rate(True, 1) is None
    assert queue_completeness(10, 20, 0) == {
        "due_complete": None, "source_complete": None}
    assert queue_completeness(10, -5, -5)["due_complete"] is None
    assert happiness_proxy(-3) is None
    assert happiness_proxy(True) is None
    assert happiness_proxy(math.nan) is None
    assert happiness_proxy(3) == 3
