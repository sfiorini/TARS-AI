# Code review G3b1 R7 (Sonnet)

I'm writing up the findings now. One P2 reproduced: a bus write fault during a stopped recovery tail gets reported as a failed disarm.

**Round 6 findings: all closed in the code.**
- **Probe "disarmed" before verification:** the new `_outputs_started` flag keeps `disarmed` False.
- **Schedule oracle:** tickets and captured readbacks are now recorded under the control lock.
- **Early assertions:** both tests now wait for the owner callback.
- **Guard-found expiry:** `require_live` raises `LeaseExpired`.
- **Talk cue with a failed disarm:** the slot holder is now covered.
- **Test `match=` and stale comment:** both done.

**[P2] A verified disarm after a write fault is reported as "verified servo disarm failed", and the real cause is lost**

[maintenance_owner.py:550-575](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:550), with 592-597 and 605-607.

- **Reason:** `suspended_unconfirmed` is `disarm_requested and not hardware_state_certain`. An active-write I/O fault makes the hardware state uncertain even when the new `_apply_disarm()` readback verifies. Round 6b added `aborted is True` to `disarm_requested`, so every stopped or aborted tail now matches.
- **Case (reproduced):** a sequence is in its recovery tail, the operator presses stop (answer `finishing`) or aborts (answer `recovering`), then the next burst raises `OSError`.
  - Result: holder failure and maintenance latch are both `verified servo disarm failed`.
  - Actual state: outputs `off`, the readback verified, and `servo.fault_cause` is `('failure', 'simulated bus write failure (test)')`.
  - A talk cue stopped in its tail does the same.
  - The same tail with no stop or abort reports the bus error correctly.
- **Effect:** the runtime and slot handling stay correct. The operator is told the disarm failed when it did not, and the bus fault is hidden. This breaks the cause rule of this round ("status() reports that cause") and table rule 3.
- **Why tests miss it:** `_sequence_in_tail` and `_talk_in_tail` start the tail with `runner.cancel`, so `aborted` stays False. No row combines a stop or abort on a tail with an I/O fault.
- **Fix:**
  - Have `ServoLoop` record that a verified disarm actually failed, with a flag set in `_apply_disarm`'s failure branch and the outer `except`. `fault_cause` is not enough, because it keeps only the first cause.
  - Use that flag to choose the text "verified servo disarm failed", otherwise use `_servo_fault_text`. Keep the current state transitions.
  - Add rows for stop and abort on a tail followed by an I/O fault (sequence and talk).

**[P3] The watchdog cause text is wrong** ([servo.py:1778](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/servo.py:1778)). The site faults on any single MODE1 or MODE2 repair during monitored maintenance, and there is no limit. Say "watchdog repaired the PCA9685 mode registers during maintenance".

**[P3] The abort or disarm error can say "failed" for a verified disarm** ([maintenance_owner.py:2458-2464](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:2458)). On a servo already faulted by an expiry or a sensor, `disarm(wait=True)` raises even though the readback verified. The message then starts "verified disarm failed:". Raising is fine; the flag from the P2 fix can choose the wording. I found this by reading, not by running it.

**[P3] `servo_exited` still latches generic text for a live voice movement** (`maintenance_owner.py`, `servo_exited`). `servo_main` passes `reason=None` after a servo fault, so "servo owner exited during voice movement" is latched before `status()` can report the cause. This predates the round and was found by reading. Falling back to `fault_cause` would fix it.

**What else I checked**
- **Readers of `disarmed`:** the flag is set under the control lock before `driver.init` and cleared only at activation or a verified disarm. I found no reader that needs the other meaning.
- **Verified disarm after a write fault:** apart from the P2 text, I found no problem with release or slot.
- **Raising from `_abort` and `_disarm`:** the voice-play cleanup, the core abort RPC and the control server handle the error. I found no half-done bookkeeping with a safety effect.
- **Lock order:** no new inversion; reading `fault_cause` is owner lock then control lock, as before.
- **Changed existing tests:** the tighter `match=` strings, the rename, the callback waits and the recording lock look right.
- **Outcome table:** I found no wrong expected value among the existing rows. The missing combination is the one in the P2.
- **Tests run:** `outcomes`, `fault_cause`, `r6_disarm`, `r6_abort_disarm`, `r6_expiry` and `r6_talk_disarm` all pass. I did not run the full suite, the schedules or the Pi.
- **Reproduction:** [test_tail_io.py](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/a9e5b359-5117-4bd6-ac5c-52855566c6d6/scratchpad/exp/test_tail_io.py), outside the checkout. The checkout is unchanged.

SIGN-OFF: REJECTED — a stopped or aborted recovery tail hit by a bus write fault is reported as a failed disarm although the disarm verified, and the real cause is lost (reproduced)
