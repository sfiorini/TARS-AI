# C3b code review R6 (Sol)

Round 6 review of `53afec9`. No P0–P2 findings.

[P3] The name-question test passes if the reply is never stored. When the write for “My name is Tefamo” fails, `NMU1` checks that TARS speaks the question and that it has no index row. I suppressed the assistant write in memory and the test still passed. Assert that the assistant turn exists in the store and has no index row, as `RV39` does for the reminder reply. [test_m5g5c3b_outcomes.py:991](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/tests/test_m5g5c3b_outcomes.py:991)

[P3] The back-off schedule test can fail across 03:00. I reproduced it by seeding row-less “I moved to Dallas” and indexed “I like tea” at 02:59:59, then letting the gate check at 03:00. The indexed tea turn now predates the current slot, so consolidation correctly starts and the test fails. Use a fixed wall clock for both fixture setup and the gate. [test_m5g5c3b_fixes6.py:91](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/tests/test_m5g5c3b_fixes6.py:91)

Both gate lookups passed the tap test. I verified that the oldest eligible turn drives the startup check, a failed repair backs off, and row-less work becomes eligible again when the wait expires. I found no new path to mid-turn consolidation, a tight retry loop, or a stranded backlog. An earlier thread exiting after the baseline reproduced the parent test’s failure. The revised test passed that scenario and still failed when the second cue ran on a second thread. All six focused test files passed. The checkout stayed clean.

SIGN-OFF: APPROVED — The gate and worker-thread fixes hold, with two non-blocking test findings.
