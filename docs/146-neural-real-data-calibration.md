# Neural layer on real data + confidence calibration (v1.148.0)

Constant: user P00. Proof hole: weights were never learned from real
outcomes and stated confidence was never calibrated.

## Debate (VM + core)
VM Claude Code, Antigravity Gemini, and core Ollama Qwen were consulted;
core Claude Code was not logged in on the core and could not answer.
Convergence with Claude's premise attack: a neural net is not the
requirement, learned parameters are; proxy labels are not training
targets; temporal split train/calibration/test; calibration measured
before claimed; shadow-first, never auto-approve.

## Implemented
- modules/neural_real.py: isotonic-bin Calibrator (no data -> raw score
  flagged uncalibrated), numeric-only feature extraction from the chief
  register (no titles/names), temporal train/calibration/test pipeline
  training the existing MLP (modules/neural.py) vs logistic baseline,
  and a user_model hook calibrating stated confidence on observe()
  (owner corrections never calibrated down).

## Measured (2026-12-15, chief register)
- n=192 items (done 36 / open 156), labels 292, predictions 980,
  thought_labels 1219, corrections 15.
- Temporal split train 96 / calibration 48 / test 48.
- Held-out test: MLP accuracy 0.583, AUC 0.927, logloss 0.611;
  logistic accuracy 0.896, AUC 0.927, logloss 0.545;
  majority 0.583.
- ECE before calibration 0.264, after 0.273: calibration did NOT help
  on this window. Positive rate drifted (test 20/48 done vs far lower
  in train), so the calibration slice no longer matched the test slice.
- Synthetic stationary check (tests): isotonic calibration corrects
  overconfidence and stays monotone. That proves the mechanism, not
  real-world calibration.

## Premise fates
- "Neural net beats simple model here": fallen on this window
  (logistic wins accuracy/logloss; AUC tied).
- "Confidence is calibrated": fallen (ECE 0.264 raw).
- "Calibration fixes it": fallen under temporal drift; undecided under
  stationary data (synthetic mechanism works).
- "Learned weights + held-out verdict machinery": survived, now real.
- "Neuralization complete = capability proven": fallen. Proof stays 31;
  this is Update, not Evolution. Inventory increment 0.

## Next proof hole
Resolved-outcome volume: corrections 15 and done 36 are too few and
drift-dominated. Needs >=200 resolved non-proxy events with minority
>=30 (constructed threshold, Jeff confirmation pending), rolling
recalibration, and two consecutive windows beating logistic before any
gating use. Shadow/log-only until then.
