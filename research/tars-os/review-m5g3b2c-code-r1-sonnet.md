# M5-G3b part 2c code review R1 (Sonnet)

Review of 248e7b6 (base bb63032): three blocking or minor groups below, one P2 on docs, one P2 on outcome reporting, and the rest P3. I found no way for a gesture to start for a turn that is over.

**[P2] `docs/deployment.md:1997-1999`, `1665-1666`, `52-54`: the guide still says talk gestures do not play**
- **Reason:** the "Live producer" paragraph says part 2c "is not built: the servo records the cue and plays nothing, so no talk gesture plays in this build". It contradicts the new "Playing cues" paragraph just above the switching order. Lines 1665-1666 and 53 also say "the servo plays no talk cue".
- **Failure case:** a person reads that paragraph, turns both switches on and enables a session believing nothing can move. The robot then waves or shrugs.
- **Also wrong:** the dial rows say `TIME_SCALE` and `AMPLITUDE` change nothing, but the cue's sequence is built after dials.
- **Fix:** delete or rewrite these sentences. In the health bullet, also add `cue_id` to the `last_cue` fields.

**[P2] `src/tarsos/maintenance_owner.py:2413-2416` (`servo.py` `_run_queued_arm`): a hardware failure on the first burst is reported as `cancelled`**
- **Reason:** every arm that ends with `wrote=False` becomes `cancelled`, including `failed: ...` and `refused: ...` endings. `wrote` only means `send_burst` returned. A transfer that raises may have written some registers.
- **Reproduced:** `OSError(5)` on the first `write_burst` gave `TalkCueOutcome('cancelled', 'failed: [Errno 5] I2C remote I/O error')`, with the loop faulted and the owner latched.
- **Why it matters:** an I2C error is realistic on the Pi. `last_cue` and the log then call a latched fault a cancellation, and the guide defines `cancelled` as turn end, stop or bus loss before the first write.
- **Fix:** have the completion say whether it was a cancellation or a failure. Report failures and non-cancellation refusals as `refused`, with "a write may have happened" when output had started. Add a row for a first-burst I/O error.

**[P3] `maintenance_owner.py:2391-2405`: `refused` although the burst was written**
- **Case:** the write itself blocks past `TALK_COMPLETION_WAIT_S` (35 s), after the first-write predicate, and then completes. The owner faults, waits, and returns "refused: the owner did not answer the cue in time".
- **Reproduced** with the wait shortened to 0.5 s: outcome `refused`, bursts = 1.
- **Fix:** after the second wait, if `completion.wrote`, say the write happened.

**[P3] `maintenance_owner.py:2383-2388`: an exception after `arm()` releases the store lock while a write is still possible**
- **Case (constructed):** `_run` calls `self.status()` after queuing the arm. If that raises, `prepared.state` is `running`, so nothing is abandoned or disarmed. The cue reads `refused` and the lock is released while the arm can still write. I found no realistic way to make `status()` raise here.
- **Fix:** in the `except`, if the arm was queued, fall through to the completion wait, or disarm and wait before returning.

**[P3] `docs/limitations.md:94` (L69) is out of date**
- It says row TM is "still red", the 20 ms bound is not met and no Pi timing was run. The switch interval fix came after that text, row TM passed here, and the brief gives Pi measurements.
- **Fix:** state the current result and drop the "compiled-sequence cache" follow-up.

**[P3] `tests/test_m5g3b2c_outcomes.py`: some rows can pass for the wrong reason**
- **S1** (line ~386) accepts `started`, `refused` or `cancelled`. If the wait for the first burst timed out, it would still pass. It also checks no stop result, only that the session ended. Require bursts > 0 and `started`.
- **E3** (line 690) asserts only that the loop ended and at least one burst was written, not the clean stop (outputs off, lock and slot free).
- **R2** sends the meanwhile cue for the same turn, not the new turn the table names.

**What I checked**
- **Turn state:** connect, reconnect, burst order, bus loss, receiver exception and shutdown. The reducer publishes SPEAKING before `PlayGesture`, and the owner rechecks at acceptance and at the first write.
- **Cue worker:** one held or running cue, the event loop never waits on it, close and offer races, daemon at shutdown.
- **Stopping loop:** the early return revokes the lease and grant and ends the holder. An arm queued after the loop's `finally` is abandoned once `terminated_event` is seen.
- **Other items:** the switch interval placement, the control drain (never runs after dispatch, so safety stop is not delayed), the client reset handling, the INA260 gap in phase windows and the probe, the replay single parse, and the core warm-up thread.
- **Weakened tests:** I found none. The `refused` to `cancelled` edits match the agreed definition.
- **Tests run:** `tests/test_m5g3b2c_outcomes.py` twice, 57 passed each time, plus the two throwaway experiments, since removed. I did not run the full suite or anything on the Pi.

SIGN-OFF: REJECTED — two P2s: the deployment guide still says no talk gesture plays, and a first-burst I2C failure is reported as `cancelled`.
