# Code review G3b1 R3 (Sonnet)

Round 3 review of dd5cf1f..28ba3c6.

**1. Round 2 findings.** All are closed in the code:

| Round 2 finding | How it is closed |
|---|---|
| Sol P1: ticket completed without a readback | `_end_unstarted_arm_locked` no longer touches tickets |
| Sol P2: old settle drops a newer arm | the request is submitted in the same owner-lock section as the newer-holder check |
| Sol P2: runtime left suspended after a late disarm | the release is recorded on the holder and consumed once, apart from the narrow window in the last P3 |
| Sol P2: socket staging tests miss the gate | the hold is in the staging burst, and reaching it is asserted |
| Sol P3 and Sonnet P2: disarmed review counts as held | `_holds_servo` skips `review_pending`, and the payload-free settle path is gone |
| Sonnet P2: stop during the guard records a fault | a terminal state is no longer overwritten (only partly to decision 5, see P3) |
| Sol P3: catalog memo | a frozen calibration copy is cached |
| Sol P3 and Sonnet P3: voice release assertion, frame count, `observe_probe` lock order | fixed |

**2. Findings**

**[P2] A stop during staging can answer `unconfirmed` although its disarm was verified** (`src/tarsos/servo.py:1545-1548` with `:1647-1648`). This was brought in by point M.

- **Cause:** on `BurstStopped`, the loop runs `_apply_disarm()` and then `_end_unstarted_arm_locked`. The cancel signal is still set, so that sets `_pending_disarm` again until the next frame, about 20 ms later.
- **Interleaving:**
  1. The fence refuses the staging burst.
  2. The settle submits its request before the loop takes `taken`.
  3. The loop's readback completes the settle's ticket and wakes it.
  4. The loop marks the disarm pending again.
  5. The settle reads `stop_settled()` as false and answers `unconfirmed`.
- **Reproduced:** I forced that order with a stop at the first staging burst's gate read. All four sources answered `unconfirmed`, 32 of 32 runs.
- **Without forcing:** it happened once in 64 runs (voice).
- **Round 2 comparison:** dd5cf1f answered `stopped` in all 32 forced runs.
- **Effect:** the operator or speaker is told the stop is not confirmed when it was. Nothing moves.
- **Fix:** in that branch, when `output_started`, set `_pending_disarm = True` and `_arm_in_progress = False` under the control lock before `_apply_disarm()`. Do not mark it again afterwards; keep the `_end_unstarted_arm_locked` call only for the other case. With this patch in a scratch copy, all 64 forced and unforced runs answered `stopped`. I did not run the suite against it.
- **Test to add:** the forced order above, expecting exactly `stopped`.

**[P3] The schedule test does not reach several required moments** (`tests/test_m5g3b1_stop_schedules.py`)

- **The fence waits for staging to end:** the harness's `fence` calls `_idle_at_fence`, which reads `loop.disarmed`. That takes the control lock, which the loop holds throughout staging. So a "staging" stop is not fenced until all staging bursts are written, and the P2 above stays hidden.
- **Moments reached by their hook, over 200 seeds:**

  | Moment | Hit | Fired from the test thread instead |
  |---|---|---|
  | recovery | 0 | 26 |
  | review | 0 | 5 |
  | active | 1 | 35 |

- **Never exercised:** no schedule got a `finishing` answer.
- **Lenient judging:** `unconfirmed` is never judged, and was 119 of 405 answers.
- **Fix:** read the flags without the lock. Give recovery, review and active their own wait instead of the 0.1 s forced fire. Require each moment to be hit at least once. In schedules with one stop, no slow readback and no newer operation, require `stopped` or `idle`.
- **With only the lock-free read:** all 200 seeds still pass.

These moments are required by fix decision 8. I rate this P3 because it is a test gap rather than a product fault.

**[P3] Fix decision 5 is only half in the code** (`src/tarsos/servo.py:1562-1582`)

- `cancelled_before_output` changes only the completion label. `on_expiry` and `on_start_refusal` still run after a counted stop.
- The terminal-state check covers the case where the settle ran first.
- If the guard raises for another reason after the fence but before the settle, the operation becomes `faulted`. A lease that expires there also latches an owner fault.
- I did not reproduce this; it needs a narrow window.
- **Fix:** skip both callbacks when `cancelled_before_output`, and end the operation as aborted.

**[P3] A late release can still be lost in a very narrow window** (`src/tarsos/maintenance_owner.py:2293`)

- This needs the settle to have timed out, and a new arm to replace `_prepared` after the verified disarm but before the listener reads it.
- The old holder's resume then never runs.
- I found this by reading only, and the window is tiny.
- **Fix:** keep the pending holder in its own field until it is released.

**What else I checked**

- **Lock order:** I found no loop-thread path that takes the owner lock while holding the control lock. The settle can now hold the owner lock while waiting for the control lock during staging, and staging does not need the owner lock.
- **Terminal states:** a real start failure still latches the owner fault, and the servo fault is still set before the readback, so a fault is not hidden.
- **Changed tests:** the changes look right, including `test_servo.py` now requiring a readback before the abort is acknowledged.
- **Test runs:** I ran my own scratch harnesses on top of the schedule test, including all 200 seeds with no invariant failures. I did not run the full suite or the mutation reverts.
- **Checkout:** left unchanged. No robot or network calls.

SIGN-OFF: REJECTED — point M makes a verified stop during staging able to answer `unconfirmed` (P2, reproduced, not present at dd5cf1f).
