# M5-G2 implementation review R6 (Sol)

Reviewed `48286f0`. All 716 focused tests passed locally with simulated hardware. I found no blocking defect.

**[P2] The check-only regression bypasses the loop scheduler.** The test calls `_safety_checks()` directly, so it still passes when `run()` skips that call. In a scratch probe, a simulated write started on a fresh sample and took 205 ms. The real loop faulted on its next check-only tick with no additional INA260 read. Use that scenario in the regression to pin the fault to the scheduled tick. Confidence verified. [test_burst_write_gate.py](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_burst_write_gate.py:179)

**[P3] The burst tests leave three contract details unpinned.** Removing the driver lock, dropping the staging fallback to the INA260 read-start time, or incrementing the frame counter after refusal each left the new burst test file green. Scratch probes verified the committed behavior in all three cases. Assert lock ownership inside the predicate, exercise staging after an initial INA260 read error, and compare position, velocity, frame count, and last-write time across a refusal. Confidence verified. [test_burst_write_gate.py](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_burst_write_gate.py:157)

Removing each freshness check independently failed its corresponding test for delayed MODE1, delayed MODE2, slow target computation, check-only freshness, and delayed staging. With `before_write=None`, transport operations, payloads, events, and outcomes matched round 5 on the burst, fallback, and strict-failure paths. The farewell regressions failed on their respective mutations. A real `Task.cancel()` during `aclose()` propagated with the original provider error as context and discarded the held text.

Verification was local. The full suite and Pi were outside this review run. All probes and mutations ran in an isolated scratch copy.

SIGN-OFF: APPROVED
