# M5-G3b part 2c code review R2 (Sonnet)

Round 2 review of `248e7b6..b2be5a8`: every round 1 point taken for fixing is fixed, and I found nothing at P0 to P2.

**Findings**

- **[P3] `docs/deployment.md:52-54`: a changed sentence is not true.**
  - **Reason:** it says neither a talk cue nor an emotion TTL holds the sequence runner, and in the same sentence that the servo now plays talk cues. A playing talk cue holds the owner slot.
  - **Failure case:** an operator starts a movement during the roughly 11 s of a talk sequence and is refused with "another maintenance operation is still active". This fails closed.
  - **Fix:** say that a playing talk cue holds the owner, so a movement is refused until it ends, and that only the mixer's quiescence check ignores talk cues.
- **[P3] `maintenance_owner.py:3461`: the probe arm path does not treat `LoopEndingRefused` as a cancellation.**
  - **Reason:** `_arm` catches it together with `SafetyStopRefused`, but the probe path catches only the latter. A loop-ending refusal falls to `except BaseException`, which marks the probe `faulted`. Before this change the arm was queued and then dropped.
  - **Failure case:** a probe arm that coincides with service shutdown answers as a fault. No expiry is latched and the process is exiting.
  - **Fix:** add `LoopEndingRefused` to that `except`.
- **[P3] `servo.py:1454, 1489, 1750`: a few constructed exits can report `cancelled` for a failure.**
  - **Cases:**
    - Line 1750: a cancellation during staging, then the disarm readback raises and latches a fault, and the cause stays `cancelled`.
    - Line 1489: `_apply_disarm` raises in the pending-disarm branch, and the `finally` still fires `cancelled`.
    - Line 1454: the loop thread dies from an unexpected exception without setting the fault flag, and the queued cue is `cancelled`.
  - **Effect:** each needs a coincidence or a bug, and only the outcome word is wrong. No write or gate is affected.
  - **Fix:** choose the cause from the fault and disarm-failed state at the moment of firing.

**What I checked**

- **Red without the fix:** I ran the new tests against the `248e7b6` source in a scratch copy.
  - Outcome rows K1 to K8, K10, K12 and K13 failed. K9 passes on the old code too.
  - The new arm-refusal, connection, core and servo-process tests also failed.
- **Green at `b2be5a8`:** these test files all passed, run one at a time from a scratch copy:
  - the six `test_m5g3b2c_*` files
  - `test_m5g3b1_cue_accept`, `_first_write`, `_r6_expiry` and `_conversation`
  - `test_m5g3b2a_terminal_holder` and `test_servo_main`
- **Connection number:** it is read at receipt with no await after the turn-state feed. The turn, bus and connection are read under one lock hold, both at acceptance and at the first write.
- **Completion exits:** I went through every `fire` call and every return after the commit. A written burst is always `started`. A lease that runs out is `refused`, and only the cue's own expiry is `cancelled`. The fail-closed path for a late answer is unchanged.
- **`arm()` against stop and loop end:** the check is under the same lock as the final cleanup, so an arm is either refused or dropped by that cleanup. The maintenance and voice arms behave as before; the probe path is the P3 above.
- **Receiver, shutdown and warm-up:** an unexpected error now reconnects, and cancellation still ends the receiver. A failing helper task no longer skips the socket close or the thread join. The warm-up starts after `READY=1`.
- **Changed older tests:** I found none weakened. The two `refused` to `started` changes follow the late-answer rule.
- **Docs:** the old "no talk gesture plays" sentences are gone from the deployment guide. The dial rows match how the cue is built.

I did not run the full suite or anything on the robot or the Pi, so the Pi timing numbers in L69 are unverified. I changed nothing in the checkout.

SIGN-OFF: APPROVED — the round 1 findings taken for fixing are fixed with tests that fail without them, and only three fail-safe or cosmetic P3 items remain.
