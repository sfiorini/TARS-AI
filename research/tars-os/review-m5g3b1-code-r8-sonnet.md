# Code review G3b1 R8 (Sonnet)

**Round 8 review of `0fd48ed` against `a5f87bd`: two P2 findings, both about the reported cause. I found no change to states, releases, locks or outputs.**

**[P2] A verified disarm is still recorded as "verified servo disarm failed" on a stopped or aborted holder.** [maintenance_owner.py:589](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:589)
- **Reason:** the last loop in `status()` still writes the literal text whenever `suspended_unconfirmed` is true. That only means the hardware state is uncertain, which an active-write fault causes even when the readback verifies. This round changed the latch, not this line.
- **Case (reproduced for sequence, talk and voice, each with abort and stop):** an active frame write is in flight, the operator aborts or stops so the holder becomes `aborted`, then the write raises `OSError`.
  - The holder ends `faulted` with `failure='verified servo disarm failed'`.
  - At the same moment `disarm_failed=False`, the outputs are off, and the latch and `fault_cause` give the bus error.
- **Effect:** the operator sees a false disarm failure in the holder's `failure`, which status and probe details publish. It is round 7's P2 with different timing.
- **Fix:** use `self._fault_text("probe" if held is probe else "operation")`. It still gives the disarm text when the flag is set. Add active-phase rows for "abort, then write fails" and "stop, then write fails".
- **Reproduction:** [test_r8.py](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/b63c1cfc-2b1d-4f16-ada5-fc49e8c95534/scratchpad/exp/test_r8.py)

**[P2] Both voice-start handlers report "verified disarm failed" for a disarm that verified, and latch it over the real cause.** [maintenance_owner.py:1056](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:1056) and [:1072](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:1072)
- **Reason:** `disarm(wait=True)` raises on any already faulted servo, and also on a timeout. Neither handler reads `disarm_failed` or uses `_fault_text`.
- **Case:** a voice request is accepted, then the disarmed servo faults (for example an INA260 protection sample) before any `status()` call. Either the start is then rejected, or the start deadline passes.
- **Reproduced:** I injected the fault latch directly rather than through a sensor sample. Both paths latch `verified disarm failed after voice start …: servo owner could not verify a safe disarm fence`, with `disarm_failed=False` and outputs off.
- **Effect:** the sensor cause is lost for good, because the first latch wins.
- **Fix:** word both as `_disarm_failure` does, and latch `_fault_text("operation", …)`. Say "verified disarm failed" only with the flag.
- **Reproduction:** [test_r8v.py](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/b63c1cfc-2b1d-4f16-ada5-fc49e8c95534/scratchpad/exp/test_r8v.py)

**P3**
- **Talk first-write abort rows still not closed.** [test_m5g3b1_outcomes.py:608](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b1_outcomes.py:608) and `:626` wait for the request's entry in `_cancelled_request_ids`. `_abort` adds it before ending the holder or setting the cancel signal, so the write can still be released too early. Wait on `loop._cancel_signal.is_set()`.
- **Status-first protection rows can pass without reaching their moment.** Nothing asserts that the `status()` inside the readback ran before the callback. Record that it did and assert it.
- **Expiry callbacks in `disarm_pending`.** [maintenance_owner.py:1970](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:1970) and `:2879` latch the disarm text on any servo fault. I found this by reading and found no realistic way to reach it.
- **Probe expiry wording.** `_disarm_failure` always asks for the "operation" wording, so a probe's expired lease reads "operator lease expired".

**Round 7 findings**
- **Closed in the code:**
  - stopped tail followed by a write fault
  - staging protection cause
  - voice exit cause
  - the three misleading servo texts
  - `consume` raising `LeaseExpired`
  - waiting for the readback in the I/O rows
  - the fresh arm in `voice-tail-abort`
- **Partly closed:**
  - The wrong disarm text is fixed in the latch and in `_disarm_failure`, but remains on the paths in the two P2s.
  - The talk first-write rows are still open (first P3).

**Behaviour:** which holder ends `faulted`, and when, is unchanged in `status()`, `servo_exited`, the start-failure and expiry callbacks, `_disarm_failure` and `_check_safety`. Only the texts and the new flag differ. The control lock is re-entrant, and I saw no new lock-order inversion.

**Checked:** the round diff and the round 7 reports. `outcomes` (41), `cause_texts` (22) and `unused_grant` (1) pass. I did not run the full suite, the schedules, mypy, ruff or anything on the Pi. The checkout is unchanged.

SIGN-OFF: REJECTED — a verified disarm is still reported as failed on holders aborted or stopped around a write fault, and in both voice-start handlers, where the false text also replaces the real cause.
