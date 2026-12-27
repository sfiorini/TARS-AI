# C3b code review R5 (Sol)

Round 5 review of `ccc9908`. No P0–P2 findings.

[P3] The first 03:00 consolidation check after restart can miss older work. I reproduced this with “I moved to Dallas” stored before 03:00 without an index row and “I like tea” indexed after 03:00. Round 4 would run immediately. Round 5 uses the newer turn’s timestamp and leaves Dallas unrepaired until the idle condition is met. Use the oldest turn in the full backlog whenever repair back-off is inactive. [core.py:2114](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/core.py:2114)

[P3] The tap regression test now pauses the first lookup, leaving the fallback lookup untested. If the gate moved between the two lookups, a tap while fetching a row-less Dallas turn could start consolidation mid-turn and the test would still pass. Pause the fallback lookup in the row-less case. [test_memory_core.py:843](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/tests/test_memory_core.py:843)

Both worker completion orders passed through the reducer for model replies and fixed replies decided by the memory phase. I traced reminders, name replies, forget dialogue, and whole memory-phase failure through their storage paths. The ten-minute back-off, retry with newly indexed work, restart, and failed embedding enqueue passed focused tests. Six test files passed, including both changed stand-ins. The checkout remained clean.

SIGN-OFF: APPROVED — The reply-indexing race and both round 4 repair findings are closed, with two non-blocking follow-ups.
