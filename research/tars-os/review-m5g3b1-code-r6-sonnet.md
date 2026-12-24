# Code review G3b1 R6 (Sonnet)

Review of `d7e9aae` against `1358bd1` (round 6): I found two P2s, both reproduced. The checkout is still clean.

**[P2] A probe lease expiry found by the first-output guard is no longer latched (regression)**
[maintenance_owner.py:2866-2872](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py)
- **Reason:** `probe_first_output_guard` calls `_authority.require_live`, which raises `ValueError("maintenance lease expired")`. That happens before the loop's own `LeaseExpired` check. Since point B, only `LeaseExpired` counts as an expiry.
- **Case:** the probe's arm passes the top expiry check, then the guard waits on the owner lock until the lease runs out.
  - At `d7e9aae`: probe `faulted`, maintenance latch `None`, loop not faulted, so new work is accepted.
  - At `1358bd1`, same test: latch `probe operator lease expired`.
- **Impact:** nothing moves, but a real expiry is no longer recognized.
- **Fix:** in the guard, when `require_live` fails and `now >= active.expires_at`, raise `LeaseExpired`. Add this case as a test.

**[P2] A stopped or aborted talk cue stays `aborted` when its disarm fails**
[maintenance_owner.py:533-579](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py) and 1674-1677
- **Reason:** point C1 looks only at `_suspended`. A talk cue never suspends the runtime, so it is never listed there.
- **Case:** a talk cue is running, `verified_clean_stop` raises, then a safety stop or an operator abort arrives. I reproduced both.
  - The holder stays `aborted`.
  - The loop reports `disarmed=False` and `hardware_state_certain=False`.
  - The owner fault reads `servo safety loop fault`, not `verified servo disarm failed`.
- **Impact:** this breaks the binding decision that such a holder becomes `faulted`. The stop answer is still `unconfirmed`. In part 1 only an in-process `accept_talk_cue` can reach it, but part 2 will send cues.
- **Fix:** have C1 also consider the holder that still has the slot (`_reservation.holder` / `_prepared`), not only `_suspended`. Add a talk cue test for both paths.

**[P3] The D1 gap test can pass for the wrong reason**
[test_m5g3b1_r5_failures.py:239](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b1_r5_failures.py)
- `pytest.raises(ValueError)` has no `match`. A stale INA260 sample (older than 200 ms on a slow machine) also raises `ValueError`, so the test could pass without the runner check.
- **Fix:** add `match="not live"`.

**[P3] Stale comment in the schedule test**
[test_m5g3b1_stop_schedules.py:723](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b1_stop_schedules.py)
- The comment still describes `_RUNTIME_REFUSALS`, which was removed. Delete it.

**Round 5 findings:** all are closed in code, not only in tests, except the sample-gap P3, which you deferred.
- **CLI "disarmed" claim:** closed for probes. The talk cue case above is the remaining hole in the failed-disarm rule.
- **Staging write error after expiry:** closed.
- **Frame and final-readback lease revocation, and renewal:** closed.
- **Abort before first output:** closed for sequences and probes.
- **Schedule oracle, fresh-arm check, `r4b` assertions:** closed.

**Other decisions checked**
- I found no completion that overwrites an abort or a failed disarm. An abort during the evidence write stays `aborted`, and a stop leaves the review open.
- I found no renewal wrongly refused or allowed that has a harmful effect.
- I found no new lock-order inversion.
- The changes to existing tests are right.

**Tests run:** `r5_abort_window`, `r5_failures`, `r5_readback`, `r5b_review`, `r4b_exits`, `test_motion_cli` and `stop_schedules` all passed. I did not run the full suite or the Pi run.

SIGN-OFF: REJECTED — a probe lease expiry found by the first-output guard is no longer latched, and a talk cue whose disarm fails stays `aborted` instead of `faulted` (both reproduced)
