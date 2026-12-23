# M5-G2 implementation review R5 (Sonnet)

**M5-G2 implementation review, round 5, Reviewer 1, commit `9d50fb5`**

I found no P0 or P1 problem. All the round 4 findings are fixed, and I found nothing the fixes broke. One test gap should be closed.

## Findings

**[P2] No test fails if the check before each capped burst is removed**
- **File:** `src/tarsos/servo.py`, `_step` (the `_capped_sample_stale` call just before `send_burst`); `tests/test_ina260_stale_gate.py`.
- **Claim:** fix item 1(b) is correct and needed, but no test covers it.
- **Analysis:** the check after each frame's sample attempt catches every case the new tests build. Only time spent between that check and the write, such as a slow `targets_fn`, reaches the pre-write check alone.
- **Evidence:**
  - With the call replaced by `pass`, the stale-gate, check-schedule and parity tests all pass.
  - With a `targets_fn` that takes 250 ms once, the mutated code sends a capped burst on a 250 ms old sample. The committed code refuses it.
  - Removing the gate on check-only ticks only fails nothing either, apart from the direct `_step` test when the whole `_safety_checks` call is removed. That case only delays the fault to the next frame, at most about 20 ms.
- **Recommendation:** add one test with a slow `targets_fn` that asserts no burst and a fault. Optionally add one that asserts the fault time comes from a check-only tick.
- **Confidence:** verified.

## Round 4 items

| Item | Result |
|---|---|
| 1, stale sample | Fixed. In 1,500 random capped runs (write latency, read latency, failed reads), the oldest sample behind any burst was 200 ms. `d43f48e` sent 124 bursts on older samples. |
| 1, false faults and uncapped arms | Over the same runs, there was no fault that `d43f48e` did not also raise, and none came later. 300 uncapped runs were identical to `d43f48e`. The gate reads no hardware. |
| 1, no counted sample | A capped write is refused. |
| 2, stray warning | Fixed. The two-links test fails on the old code. The self-reference test passes on the old code on this interpreter, as its comment says. |
| 3, `filtered_stream` | Fixed for source errors and early close, with tests that fail on the old code. By reading the code, cancellation takes the same path. A clean-end `aclose` error still propagates. |
| 4, held tail | The new cases assert exact pieces. |
| 5, word rules | Fixed. The Unicode pattern is used only for farewells, so greeting, negation and uncertainty tokenizing are unaffected. |
| 6, docs | The passages match the code. |
| 7, grammar test split | No sequence was dropped: the six parts plus the empty sequence give the same 2,015,539 sequences as the old enumeration. |

## Test runs
- The servo, talk, maintenance, INA260, emotion and movement store test files pass.
- With the `d43f48e` versions of `servo.py`, `emotion.py` and `movement_store.py` swapped in, the new tests fail for items 1, 2, 3 and 5. I added only the new constant so the tests could import.
- `ruff check` is clean.
- I did not run the full suite, `mypy` or anything on the Pi or Python 3.12.

I changed nothing in either checkout. Probes and mutations ran on copies in my own scratch folder.

SIGN-OFF: APPROVED
