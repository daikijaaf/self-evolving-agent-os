# 144 User model: confidence, time context, context graph (v1.147.0)

Constant: user P00 (the owner model is the surface every other
judgment reads; stating attributes it cannot support, or letting a
short event window rewrite the long-run record, misreads the user).
Source: owner-supplied commerce slides 2026-12-15 (750+ attributes
with confidence each; yearly / event-week / right-now budgets; four
layers raw signal, identity, user features, memory-profile; decision
trace -> user intelligence -> commerce context graph). This is the
same data approach, implemented for this OS. No private data; all
test fixtures are synthetic.

## What was built

`modules/user_model.py`, stdlib only:

- Attributes carry value + confidence + window + layer + source +
  evidence count. Below the statement threshold (0.5) the value is
  withheld, name only: the model never states what it cannot
  support. Unobserved is "unmeasured", never defaulted.
- Time windows yearly / event / session are separate records. An
  event or session observation never overwrites the yearly record,
  so a week of premium browsing is not read as a rise in income.
  `effective()` resolves session > event > yearly, each only while
  its decayed confidence stays above threshold. Half-lives: yearly
  365d, event 14d, session 1h.
- Four layers enforced: raw_signal, identity, user_features,
  memory_profile. Identity aliases resolve to one canonical user
  (NFKC + format-strip + casefold), one person across screens.
- Owner correction wins over system inference in the same window,
  same rule as psych.py.
- Sensitive attributes refused, including fullwidth respellings.
  NaN/inf/bool/out-of-range confidence and future timestamps
  refused.
- DecisionTrace: connected non-blank WHYs leading to one
  transaction. UserIntelligence: recurring WHYs across one user's
  traces, stated only with support >= 2. ContextGraph: cross-user
  attribute=value co-occurrence over stated attributes only, stated
  only with >= 3 distinct users of support, labelled "candidate",
  never a law.

## Premise attack

- "More attributes = better model" — undecided: 750 attributes is a
  vendor claim in the slides, unmeasured here; this prototype caps
  claims by confidence instead of counting attributes.
- "Confidence scores are calibrated" — fallen as an assumption:
  nothing here measures calibration; confidence is an input claim,
  decayed and gated, not a verified probability. Calibration
  against owner-confirmed outcomes is the next proof hole.
- "Event context explains deviation" — survived in mechanism
  (separate windows, tested), unmeasured on real data.
- "Cross-user patterns are laws of commerce" — fallen: support-
  gated candidates only; association is not causation and small
  support is withheld entirely.

## Verification

11 new tests in modules/tests/test_user_model.py, all passing.
Full module suite count recorded in the commit cycle report.
Degrees held soul81 / vessel90 / proof31: Update, not Evolution;
unknown-task improvement unmeasured, inventory increment 0.
