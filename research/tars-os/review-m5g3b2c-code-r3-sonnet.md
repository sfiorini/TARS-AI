# M5-G3b part 2c code review R3 (Sonnet)

Round 3 review of `b2be5a8..84e0c59`: every round 2 finding is fixed for motion, locks and the outcome handed back by the owner. I found nothing at P0 to P2, and three P3 items.

**Findings**

- **[P3] [maintenance_owner.py:2461](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:2461): a late answer with no write now reads `cancelled`, although the owner latched a fault.**
  - **Reason:** the loop's cause knows only the loop's faults, not the owner's `talk cue completion did not arrive`. This goes against "a latched fault is always refused".
  - **Reproduced:** the first-write gate was held past a shortened wait. Result: `cancelled`, "the owner faulted because the answer was late; failed: maintenance startup staging was cancelled". At `b2be5a8` it was `refused`.
  - **Why only P3:** the real wait is 35 s. A loop stalled that long should already have been restarted by the 10 s systemd watchdog.
  - **Fix:** in `_talk_outcome`, when `late` and nothing was written, set `refused`.

- **[P3] [maintenance_owner.py:2269](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:2269): "a write may have happened" is cut from `last_cue` and the log line in the late case.**
  - **Reason:** both keep 128 characters. The fault suffix at [servo.py:1809](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/servo.py:1809) repeats the failure text, and the warning comes last.
  - **Reproduced:** an Errno 121 after the owner's timeout gives a 162-character reason. The record ends at `...the servo is faulted: [Errno 121] Remote I/`. K17 checks only the untruncated return value.
  - **Scope:** the on-time case fits (about 116 characters) unless the error text is longer than about 34 characters. The guide's "the reason says a write may have happened" is not true in the cut cases.
  - **Fix:** put the warning first, or skip the fault suffix when the reason already contains the cause. Assert on `last_cue` in K17.

- **[P3] [deployment.md:1966](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/docs/deployment.md:1966) and line 2011: "ADMITS each cue" overstates it.**
  - **Reason:** a cue that is busy, or whose turn is not speaking, is never admitted. The next sentence of Playing cues already says a busy cue is dropped.
  - **Fix:** "takes at most one cue at a time". The other changed sentences are true.

**What I checked**

- **Round 2 findings:**
  - K14 to K20, the K21 reason row and two thread rows fail on the `b2be5a8` source and pass now.
  - S1 now requires the settled `stopped`.
  - K22 asserts the connection number at both the receiver and the worker.
- **Completion exits:**
  - With a loop running, the disarm now settles a pending cue after the readback. Arming is refused until then, so the completion is not overwritten.
  - I found no disarmed-state path that clears the pending disarm without firing the completion.
  - With no loop ever run, it settles at once.
  - The disarm listeners that now run first take no store lock.
  - The extra store-lock hold is one loop tick plus the disarm.
- **Other callers:** `SafetyStopRefused` is a `ValueError` with the same text, so maintenance and voice answer as before. The probe treats both refusals alike.
- **Lazy thread:** `offer`, `close` and a failing start all go through the same condition lock. The servo process has no `mlockall` that could make the late thread start fail.
- **Older tests:** none weakened.

**Test runs, one file at a time, all passing**

| Test file | Result |
|---|---|
| `test_m5g3b2c_round2` | 140 passed |
| `test_m5g3b1_cue_accept` | 38 passed |
| `test_servo_main` | 57 passed |
| `test_m5g3b1_stop_contract` | 12 passed |
| `test_m5g3b2c_servo_process` | 4 passed |
| `test_m5g3b2c_outcomes`, `test_m5g3b2c_worker_threads`, `test_doctor` | all passed |

I did not run the full suite, mypy, ruff or anything on the Pi. The checkout is unchanged.

SIGN-OFF: APPROVED — the round 2 findings are fixed with tests that fail without them, and the three remaining items are P3, two of them only on a late-answer path the watchdog should preempt.
