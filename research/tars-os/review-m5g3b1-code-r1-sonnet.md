# Code review G3b1 R1 (Sonnet)

I rejected 5a604d5: one P1 and two P2 findings. The stop fence itself held up in my reading.

**[P1] A finished talk gesture keeps the reservation until something calls `status()`**
- **Where:** `src/tarsos/maintenance_owner.py:1628-1631`, `:391-392`, `:484-489`.
- **Reason:** after the tail, the operation goes to `disarm_pending`. The `status()` call made there runs before the loop has disarmed. Only a later `status()` moves it to `completed`; `_settle_reservation_locked` does not, and nothing in `servo_main` polls.
- **Reproduced:** with a real loop thread, the first cue was `started`. One second after the verified disarm the state was still `disarm_pending`, and the second and third cues were `busy`.
- **Effects:**
  - Only one gesture ever runs unless some other request happens to call `status()`.
  - Voice and maintenance arms are refused as busy meanwhile.
  - A later `safety_stop` treats the finished gesture as held. It answers `stopped` on an idle robot and ends the session.
- **Tests:** they hide this because their wait condition calls `rig.owner.status()` (`tests/test_m5g3b1_cue_accept.py:367`, `:492`, `:596`).
- **Fix:** have the disarm listener, or `_settle_reservation_locked` when `stop_settled()` is true, complete a `disarm_pending` operation. Add a test that sends a second cue without any `status()` call.

**[P2] Voice requests are never checked against the stop time**
- **Where:** `maintenance_owner.py:630` (`_voice_play`), `:999-1000` (`_arm`).
- **Reason:** §3 A12 "In transit" requires refusing a voice request issued at or before the stop. Only the cue path reads `stopped_at`. No voice path reads `issued_at_monotonic`, so core sending it in part 2 would change nothing.
- **Failure case:** core issues `voice_play`; the stop is fenced and settles as `idle`; the request arrives afterwards. `_arm` records the new counter, so no token check refuses it. `resume()` in the settle only blocks it if no `THINKING` state effect arrives after that.
- **Fix:** in `_voice_play`, refuse when `issued_at_monotonic <= stop_fence.stopped_at`. Decide what a missing field means until part 2, and test a request that arrives after the stop.

**[P2] A refused voice request ends the conversation session**
- **Where:** `maintenance_owner.py:683` calls `_abort`, which calls `self._session.disable()` at `:2035`.
- **Reason:** `_voice_play` uses `_abort` as its own cleanup for any failure, including busy or a stale authorization. §3 lists abort, fault, disable, timeout, calibration change and restart as endings, not a busy refusal.
- **Reproduced:** during a running talk gesture, `_abort({"request_id": <other>})` returned `cancelled_before_accept` and left the session closed.
- **Failure case:** someone asks for a movement while TARS gestures. The request is refused, and gestures stay off until the CLI enables them again.
- **Fix:** split the cleanup from the operator abort, so only a real abort ends the session.

**[P3] Lock order and reservation order differ from the contract**
- **Where:** `maintenance_owner.py:1835-1841`; `:717-731`.
- **Reason:** §3 says to take the reservation, then the store lock. The cue path only peeks at the reservation, then takes the store lock, builds, and takes the reservation afterwards. `_voice_accept` holds the owner lock and then takes the store lock (`match_voice`, `approval_status`), against the documented order.
- **Failure case (from reading, not reproduced):** a voice prepare commits while the cue is building. `voice_accept` then holds the owner lock and waits for the store lock, while the cue holds the store lock and waits for the owner lock. The owner hangs. The window is very narrow.
- **Fix:** reserve before taking the store lock, as the contract says.

**[P3] An `unconfirmed` stop can leave the core runtime suspended**
- **Where:** `maintenance_owner.py:2210-2242`.
- **Reason:** the operation is marked `aborted` before the disarm. If the disarm report takes over 1 s (stalled I2C), nothing calls `resume()` when the disarm lands later.
- **Effect:** voice and maintenance stay refused until another stop or abort.
- **Fix:** resume from the disarm listener for a stopped operation.

**[P3] A stop on a `review_pending` operation can answer `idle` although outputs were on**
- **Where:** `maintenance_owner.py:2176-2201`.
- **Reason:** the loop's stop gate may disarm before the settle runs, for example when the workers are busy. `_safety_held_locked` then sees nothing held, so the answer is `idle` and the session stays enabled.
- **Fix:** have the fence or the gate record that outputs were on at this stop.

**What I checked**
- **Stop fence:** by reading, the token check covers staging bursts and active frames for sequences and probes. It also covers `arm()` clearing the signal, the change to recovery, and probe confirmation. I found no path that writes after the fence beyond the burst already past its check.
- **Talk cues:** the first-write fence and the single completion signal have no missed exit that I found.
- **D2:** the 24 h limit is still enforced at issuance, and the other dispatch checks I read are unchanged.
- **Tests:** I did not run the suite or the existing test files, only two throwaway experiments kept outside the checkout. I did not review the test files in full or redo the mutation checks.
- **Changes:** I changed nothing in the checkout.

SIGN-OFF: REJECTED — a finished talk gesture never releases the reservation by itself (P1), voice requests are not checked against the stop time, and a refused voice request ends the session (P2).
