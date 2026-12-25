# M5-G3b part 2a code review R6 (Sol)

[P2] An older stop can consume a newer movement’s withdrawal record. I reproduced this in simulation. Count stop A while idle and pause its settle before it takes the owner lock. Admit a voice request after A’s fence, then let core withdraw and abort it. When A resumes, the newer holder has already ended, so A answers `stopped` and clears its record. After the operator re-enables the session, stop B answers `stopped` via the repeat window and leaves the session enabled. Check the recorded holder’s stop token against the settle’s counter before counting or consuming the record. [maintenance_owner.py:2751](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:2751)

[P3] The queued-arm test can pass without observing the disarm callback while the abort is paused. `loop.disarmed` is already true while the arm is still queued, so the test can release the abort immediately. The abort can then return after ticket verification but before the owner’s disarm listener runs. Wait for an event fired after that listener returns, then assert the holder is still `aborted` before releasing the abort. [test_m5g3b1_r5_abort_window.py:139](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b1_r5_abort_window.py:139)

Eight focused test files passed, including the full outcome matrix. I checked holder-scoped disarms, unconditional operator disarm, lock order, abort validation, the revised withdrawal wording, the three release rows, and the rig’s clock and hook changes. The checkout stayed clean.

SIGN-OFF: REJECTED — An older settle can consume a newer holder’s withdrawal record.
