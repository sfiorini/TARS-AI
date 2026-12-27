# C3b code review R5 (Sonnet)

**Round 5 review of `ccc9908` (diff from `f18954d`): no P0, P1 or P2.**

**(a) Round 4 P2: closed**
- The shared mark is gone. All four places that store a reply now use their own request's result:
  - The model reply uses `before.user_stored`.
  - The fixed reply after the memory phase takes `user_stored` as a parameter.
  - `_record_fixed_turn` uses its own user write.
  - The forget dialogue passes `indexed=False`.
- Nothing left on the core object lets one request's worker change another reply's indexing.
- When the memory phase fails as a whole, the reply has no row, as decided.

**(b) Round 4 P3s: both closed**
- **Wait after a failed repair:**
  - Only row-less turns wait 10 minutes.
  - Turns with rows still start a run, and that run tries the repair too.
  - Rows made in the meantime are picked up by the first fetch.
  - The wait uses the monotonic clock and is kept in memory only, so a restart tries at once.
- **Embedding enqueue failure:** it is now logged and the run continues.

**(c) Breakage:** I found none. During the wait, the 03:00 check looks at the oldest turn that has a row rather than the oldest turn overall. The idle trigger is unaffected, so I don't count this as a finding.

**(d) Existing tests and stand-ins**
- **Fakes:** the changes to the tone-wiring and outcome-rig fakes only match the new field and argument. Their assertions are unchanged.
- **`test_memory_core`:** it is back to the earlier gate hook.
- **`fixes4`:** it now passes `indexed=False` itself, so it no longer checks that the core works this out. The new reducer tests (SR1, SR2, FX1, FX2) cover that for the model reply and the fixed reply after the memory phase.

**[P3] No test covers the reply rule in `_record_fixed_turn`**
- **Where:** `src/tarsos/core.py`, the last reply write in `_record_fixed_turn` (`indexed=indexed and turn_db_id is not None`).
- **Reason:** in a copy of the checkout I changed it to `indexed=indexed`, and every `test_m5g5c3b_*` file I ran still passed. Those were outcomes, fixes1–5, answers, forget_form, forget_plan, guards and properties. The implementer's report also says no row covers this path.
- **Failure case (only if the code regresses):** the user write for a reminder, name question or other fixed turn fails. The reply would then get an active row, be recalled and appear in an episode, with no request behind it. The current code is correct.
- **Fix:** add one test that refuses the user write on a `_record_fixed_turn` path, such as the name question, and asserts that the reply has no index row.

**What I ran:** `test_m5g5c3b_outcomes`, `fixes4`, `fixes5` and `test_memory_core` passed on the unchanged code. The change-and-rerun above was done in my own scratch copy, and the reviewed checkout stayed clean. I did not run the full suite, mypy or ruff.

SIGN-OFF: APPROVED — the round 4 P2 and both P3s are closed, and the only finding is a non-blocking P3 test gap.
