# Code review A11 R1 (Sonnet)

**Review of `9aba353..6c3ccf9`: no P0, P1 or P2 findings.**

`[P3]` docs/deployment.md:1925-1932 (optional)
- **Reason:** the new text names the accepted model and says a changed route reruns the acceptance. It leaves out two points from plan §3 "A11": the present route can answer with a fallback model, and that model stays "not qualified". The plan also lists a change to the route's models as a rerun trigger, separately from a change of route.
- **Failure case:** an operator sets `TARS_TONE_TAGS=1` on the gateway route and reads the acceptance as covering every model it serves. If the gateway swaps the route's members without any change to `llm.model` or the route name, nothing in this text clearly asks for a rerun.
- **Fix:** add "The route's fallback model is not qualified", and write "route, its models" in the list of triggers.

**Checked**
- **Scope:** only the three files changed. `DISABLED_TONES` is exactly `{"curious", "excited"}`. The instruction, reminder, label list, filter and mapping are unchanged.
- **Required tests:** all five are there. They cover the exact default set, each disabled label alone on the first clause, word rules with either label, the `curious` mapping with the set emptied, and removal of both tags by the filter.
- **Regressions caught:** removing either label, or adding a proven one, fails the exact-set test. Adding a proven one also fails the four-emotions test.
- **No weakened tests:** the two `curious` tests now empty the set, as the contract asks. The two `excited` tests were widened to both labels. No assertion was lost.
- **Statements in the docs and comment:** these match plan §3 and §7:
  - `curious` was one of five proven emotions in attempt 1, with precision 0.45.
  - `curious` had 4 agreed replies in attempt 2, with 40 top-up prompts.
  - `excited` was proven in neither attempt.
  - The accepted neutral false positives are 6 of 49 (12.2 %, limit 10 %).
  - Nothing authorizes installation or movement.
- **Stale references:** I searched `src`, `scripts`, `tests` and `docs` and found nothing that still says or assumes only `excited` is disabled. The older A10 mentions in `docs/STATE.md` and the plan are history. `core.py` calls the selector without its own copy of the set, and the acceptance script computes its own list.
- **Tests run:** only `tests/test_emotion.py`, which reached 100% with no failures. I did not run the full suite.

Outside this change: `docs/limitations.md` L49 still says the filter is not wired into the turn path. That was already stale after G3a and does not concern the disabled set.

SIGN-OFF: APPROVED — the code, tests and docs meet the A11 contract, with one optional P3 doc wording point.
