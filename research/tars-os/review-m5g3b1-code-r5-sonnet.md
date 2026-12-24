# Code review G3b1 R5 (Sonnet)

# Code review M5-G3b1, round 5 (0313527..1358bd1)

## Findings

**[P2] An operator abort before the first output can end the operation `faulted`, not `aborted`.**
`src/tarsos/maintenance_owner.py:1665-1677` (`unstarted`), `:2804-2816` (`probe_unstarted`), `:1931-1936` and `:2846-2850` (the `except BaseException` around `arm()`).

- **Cause:** an operator abort is not a counted stop. A start guard can refuse the arm while the loop sees no cancel signal, so `cancelled` is False. The callback then calls `_end_holder_locked(holder, "faulted", …)` on a holder the abort has already ended. Under the new precedence, that replaces `aborted`.
- **Sequence, interleaving 1:**
  1. `_run` commits `running` and releases the owner lock.
  2. `_abort` ends the holder `aborted`. Its `disarm(wait=True)` returns at once on the idle loop, and it answers `aborted`.
  3. `_run` then calls `servo_loop.arm()`, which clears the cancel signal and queues the arm.
  4. The guard refuses with "cancelled before first output", and the holder becomes `faulted`.
- **Sequence, interleaving 2:** the arm is already queued. `_abort` ends the holder, and the loop's guard runs before `_abort` calls `disarm`.
- **Reproduced:** both interleavings end `state=faulted`, runner `faulted`, no latch. At 0313527 the same two runs ended `aborted`, so this is a regression for sequences.
- **Probe:** interleaving 2 also ends `faulted`, and `_abort` answers `faulted`. By reading the code, an abort between the probe's commit and its `arm()` block reaches `except BaseException` and does the same. Probes ended `faulted` at 0313527 too, but this round's decision says an abort ends a probe `aborted`.
- **Effect:** nothing moves and nothing latches. But status, the CLI and voice reporting say `faulted` for a plain abort. A voice movement left `faulted` also makes `servo_exited` (`:717`) latch a maintenance fault.
- **Fix:** in those four places, treat the exit as cancelled when the request id is in `_cancelled_request_ids` or the holder is already `aborted`. Then there is no `faulted` outcome and no expiry latch.
- **Test to add:** both interleavings, for a sequence and a probe.
- **Reproduction file:** `/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/21882fe2-c0bf-4dd2-a387-f44230075e9d/scratchpad/exp/test_abort_window.py`

**[P3] The fresh-arm check can pass without arming anything.** `tests/test_m5g3b1_stop_schedules.py:685-711` returns silently on a "fresh functioning INA260" refusal. Refresh the sample and require the arm to be accepted.

**[P3] The `stop_first` cases in `test_m5g3b1_r4b_exits.py` check the holder state too early.** They wait only for `runner.state == "cancelled"`, which the hook sets before the code under test runs. The later no-latch check is sound, but `state != "faulted"` should be asserted after the disarm.

## Round 4 findings

All are closed in the code, not only in tests:
- **Cancelled probe blocking later arms:** every "has it ended" check now uses `_holder_finished`.
- **`RecursionError` after a pre-output expiry:** the helper ends the runner, and `_disarm` skips ended holders.
- **Counted stop versus cancel signal:** the loop now asks the fence.
- **Staging failure recorded `aborted`:** the failure now replaces the abort.
- **Late probe sample:** `fault_if_live` decides it.
- **Schedule oracle and the other test P3s:** fixed.

The pre-output ordering problem is closed for counted stops only; the operator-abort variant is the P2 above.

## Other checks

- **Protection faults:** I found no real sensor, expiry, frame, readback or staging fault on a live operation that now fails to latch or disarm.
- **Lock order:** it stays `prepared.lock` then owner lock, with no reverse path. In the gap after `prepared.lock` is released, the disarm cannot be applied until the loop thread returns, so no stop can answer before the fault is latched.
- **Probe consumers:** motion_cli now treats `aborted` as terminal. I found no path where an aborted probe counts as evidence.
- **Changed existing tests:** each change is right. The assertions removed from `r4_settle` could not fail meaningfully, and the lock-ownership assertion remains.
- **Schedule oracle:** each answer is tied to its own ticket and verified at completion. Counting a start-call fire as reached is consistent with your accepted judgement.
- **Tests run:** `r4_ended`, `r4b_exits`, `stop_schedules` and `r4_settle` passed. I did not run the full suite or the whole-movement schedules. The checkout is unchanged.

SIGN-OFF: REJECTED — an operator abort before first output can end a sequence or probe as `faulted` instead of `aborted` (reproduced; a regression for sequences)
