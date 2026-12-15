# Professional numeric integrity (v1.158.0)

Constant served: user (P00). modules/professional.py is the runnable
bookkeeping under the skills registry: descriptive statistics, NPV/IRR,
pipeline forecast, risk score, schedule conflicts. A degenerate input
there becomes a number the owner acts on. Proof hole closed: those
entry points claimed measurements for unmeasured inputs. Gate
hardening, recorded as detached accumulation under docs/87/88, not
phase-one progress. Inventory increment: none claimed. Owner-time
cost: zero; no queue addition. Soul 81 / vessel 90 / proof 31 held.
Update, not Evolution (no unknown-task improvement measured).

## Measured before (2026-12-16 probe, this cycle)

- `irr([nan, 100])` returned 10.0: the search bound reported as a
  measured IRR. `npv(0.1, [100, nan])` returned nan; rate -1 crashed
  ZeroDivisionError; bool rate True computed as 100%.
- `pipeline_forecast` with probability 2 weighted 200 on amount 100;
  NaN amount returned NaN totals; a deal missing probability crashed
  KeyError.
- `risk_score(nan, 5)` banded "low"; (0, 6) scored 0 "low" off the
  stated 1-5 scales; bool likelihood scored as 1.
- `correlation` with NaN returned nan; `linear_regression` with inf
  returned slope/intercept/r all nan; unequal lengths silently
  zip-truncated. `describe` crashed AttributeError on NaN/inf (inside
  statistics), coerced True and "2", and read bare string "123" as
  three observations. CSV columns containing nan/inf text fed float
  nan into describe.
- `schedule_conflicts` with an inverted interval manufactured a
  conflict pair; blank title/start/end silently returned no conflicts.

## Premise attack

1. "Callers validate; bookkeeping helpers may coerce." Fallen:
   probability 2 and IRR bound-as-answer are one upstream sign/parse
   error away from an owner-facing number, same class as docs/154/155.
   Counterexample: `irr([nan,100]) -> 10.0` is indistinguishable from
   a real 1000% IRR.
2. "NaN propagating to output is honest." Fallen: risk NaN banded
   "low" (a verdict, not propagation), pipeline NaN totals sit beside
   a real n, and describe crashed instead. Propagation was neither
   consistent nor labeled.
3. "Missing values should raise too." Survived as false: None/"" in
   describe/correlation/regression is the established missing-data
   shape (describe_csv depends on it) and stays skipped; only claimed
   measurements refuse. Cashflows/deals/events have no missing shape,
   so missing there raises.
4. "Hardening raises proof." Fallen: no unknown-task or calibration
   measurement changed; proof 31 held, detached cap applies.

Competition: coerce-and-clamp (probability clamp to 1, risk clamp to
scale) vs raise vs safest verdict (None/low). Raise won for claimed
measurements, matching docs/154/155; None kept only where it already
meant unmeasured (irr without sign change, correlation n<3).

## Labeled thought data (input -> required label)

- irr([nan,100]) -> refuse (never the 10.0 bound)
- pipeline probability=2 -> refuse (never weighted > amount)
- risk_score(nan,5) -> refuse (never "low")
- describe("123") -> refuse (a string is not three observations)
- describe([1,None,"",3]) -> n=2 (missing skipped, established shape)
- inverted event interval -> refuse (never a manufactured conflict)

## Change

`modules/professional.py`: one `_num` finite non-bool guard and
collection shape checks at every numeric entry point (describe,
correlation, linear_regression, npv, irr, pipeline_forecast,
risk_score); probability in [0,1], risk inputs in [1,5], npv rate
> -1, irr needs a sign change or returns None, equal-length series
for correlation/regression, CSV nan/inf text is non-numeric,
schedule_conflicts validates title and ISO interval (end > start,
matching timezone awareness) and compares parsed times.

Backtest: normal shapes unchanged (describe median 2.5 on [1,2,3,4],
npv/irr on [-100,110] at 0.1, pipeline weighted, risk band, schedule
pair, CSV missing count; existing test suite). Callers: tests only
(grep measured). Falsifier: any probe above still claims, or a normal
shape changes, rolls this back.
