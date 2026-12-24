# Code review G3b1 R2 (Sonnet)

**Review, round 2: dd5cf1f against 5a604d5**

The round 1 findings are closed in the code, but the fixes bring in two faults that block. I reproduced both with throwaway tests outside the checkout.

**Findings**

**[P2] A disarmed `review_pending` run now counts as held** (`src/tarsos/maintenance_owner.py:401`, used at `:2351`)
- **Cause:** `_holds_servo` counts any holder that is not finished, and `review_pending` is not finished. The settle then does `held = held_at_stop or ...`. That overrides `_safety_held_locked`, which correctly leaves this state out.
- **Contract:** §3 A12 step 3 says that after the disarm "the run no longer counts as held".
- **Failure:** a rehearsal reaches `review_pending` with the loop disarmed, and nothing moves. A stop through the production path (`safety_fence`, then settle with `counter` and `held`) answers `stopped`, not `idle`. A second stop does the same (`held=True, 'stopped'`, twice). This lasts until the review is done.
- **Effect:** every stop or spoken "stop" meanwhile says "Stopped." and ends the session.
- **Why the tests miss it:** `test_g_a_disarmed_review_pending_is_not_held_and_answers_idle` (`tests/test_m5g3b1_stop_contract.py:326`) passes for the wrong reason. Its `_safety_stop` helper sends `{}`, so the fence's `held` never reaches the settle.
- **Fix:** have the hold probe skip a `review_pending` operation (live outputs are already covered by `_outputs_or_pending`). Make test G pass the fence result.

**[P2] A stop during the first-output guard records the run as `faulted`** (`src/tarsos/servo.py:1552-1565`)
- **Cause:** only `StartupCancelled` now counts as a cancellation. The guards also refuse cancelled requests, with a plain `ValueError` ("maintenance request was cancelled before first output"), so `on_start_refusal` now runs.
- **Interleaving:**
  1. The loop thread is inside `first_output_guard`, doing store reads.
  2. The fence counts the stop.
  3. The settle marks the operation `aborted` and requests the disarm.
  4. The guard sees that the state is no longer `running` and raises.
  5. `start_refusal` overwrites the state with `faulted`.
- **Reproduced:** the answer is `stopped`, but `prepared.state == "faulted"`. No owner fault is latched. At 5a604d5 the set cancel signal suppressed this callback.
- **Contract:** a refusal before the first write is a cancellation, not a fault.
- **Effect:** the window is as long as the guard's store reads. A voice movement ends with terminal status `faulted` after a plain Stop. A probe takes the same refusal path.
- **Fix:** when `output_started` is False, nothing touched the hardware, so also treat it as cancelled if the generation changed or the cancel or stop signal is set. Keep the type-only rule once output has started. Test a stop sent while the guard is blocked.

**[P3] Racy changed assertion** (`tests/test_maintenance_owner.py:829`)
- The test asserts `not runtime.is_suspended` as soon as `loop.disarmed` is true.
- `_apply_disarm` sets the flag first, then writes health, and only then runs the listener that resumes. This can fail on a loaded Pi.
- **Fix:** wait, with a bound, for the runtime to resume. The new meaning of the assertion is right.

**[P3] Inverted lock order in the probe observer** (`src/tarsos/maintenance_owner.py:2639`)
- `observe_probe` holds `self._lock` and calls `_complete_after_verified_disarm`, which takes `prepared.lock`. The documented order is the reverse.
- With the real loop, `stop_settled()` is false right after that `disarm()`, so I see no reachable deadlock.
- **Fix:** move the call outside the lock, or drop it.

**Round 1 findings**
- **Closed:** overlapping stops; a finished gesture releasing itself; voice stop time and counter; the recovery-tail mark; a delayed settle and a newer operation; the store lock on completion timeout; the session generation; talk lease renewal; claiming the slot before preparing; a refused voice request ending the session; lock order in `_voice_accept`; the socket tests; the malformed answer.
- **Closed, but with the faults above:** "faults win" brought in the second P2. "`idle` although outputs were on" now over-reports, which is the first P2.

**What else I checked**
- **Disarm requests:** numbering and waiters, including requests during a readback and arms that are queued or unstarted.
- **Completion and waits:** every exit of a queued arm fires the completion, and the unbounded wait in the talk worker relies on that. The fault is latched before the readback.
- **Writes after the fence:** I found no new path.
- **Content cache:** the keys cover the file bytes and the calibration. The cue's own check at live dials still runs, and no approval or state is cached.
- **Changed tests:** the two probe/arm race tests match the new claim-first behaviour. The catalog frame bound does use the planned `duration_s`.
- **Tests run:** `disarm_tickets`, `socket_stop`, `settle_scope`, `stop_contract` and `r1b_slot` (all `test_m5g3b1_*`) pass. I did not run the full suite.
- **Checkout:** unchanged.

SIGN-OFF: REJECTED — a disarmed `review_pending` run answers `stopped` and ends the session, and a stop during the first-output guard records the operation as `faulted` (two P2 faults brought in by the fixes).
