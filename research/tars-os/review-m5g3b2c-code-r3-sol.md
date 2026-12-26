# M5-G3b part 2c code review R3 (Sol)

Round 3 review of `84e0c59`.

- [P2] The operator loses the partial-write warning after a late I²C error. K17 returns “a write may have happened,” but the log and `last_cue.reason` both cut the message at 128 characters, before the warning. I reproduced this with K17. Put the timeout and partial-write warning before the bounded error detail, avoid repeating the fault text, and assert both published outputs in K17. [maintenance_owner.py:2269](/Users/stefano/Projects/TARS-OS/src/tarsos/maintenance_owner.py:2269)
- [P2] A queued arm whose lease expires can report `cancelled` after the owner faults waiting for it. I paused the loop before it dequeued the arm, advanced past the lease deadline, and let the timeout request a disarm. The disarm cleared the pending arm and its deadline. After verified disarm, the cue reported `cancelled` with zero bursts. The same simulation returned `refused` at `b2be5a8`. Preserve the lease deadline through pending-disarm cleanup, then classify and report the expiry after disarm. [servo.py:1244](/Users/stefano/Projects/TARS-OS/src/tarsos/servo.py:1244)
- [P3] The worker reuse test can pass without the worker taking a second cue. It offers the second cue while the first may still be held and accepts either boolean result. Wait for the first cue to finish, require the second offer to succeed, and verify both cues ran on the same thread. [test_m5g3b2c_worker_threads.py:51](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b2c_worker_threads.py:51)

Five focused test files passed at `84e0c59`. Against `b2be5a8`, K14–K19, the loop-ending probe case, and the two lazy-start regression cases failed as expected. I also checked the maintenance and voice exception handling, the settled stop assertion, reconnect forwarding, and the deployment wording. Verification used local simulation. The checkout stayed clean.

SIGN-OFF: REJECTED — The operator loses the partial-write warning, and an expired queued arm can report cancellation after an owner fault.
