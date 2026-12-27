# C3b code review R4 (Sol)

[P2] A late worker can change whether another turn’s reply is recalled. [core.py:1667](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/core.py:1667)  
I reproduced both directions through the reducer. If a tapped-away user write fails late, it can suppress the reply to a successfully stored “I moved to Dallas.” If the previous reply’s worker finishes after the Dallas user write fails, it clears the flag and “How do you like Dallas?” gets an active index row and appears in a consolidated episode. Carry the request’s persistence result directly to its reply on both the model and fixed-reply paths.

[P3] A persistent index failure schedules a repair on every idle poll. [core.py:2114](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/core.py:2114)  
I held the index write failure across three due checks. Each started a run and logged the failure with zero progress. At the default cadence this repeats every 30 seconds while idle. Back off repair-only retries while allowing newly indexed turns to consolidate.

[P3] An embedding enqueue exception aborts the repair pass after commit. [consolidate.py:457](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/consolidate.py:457)  
With a failing enqueue callback, the repaired Dallas row commits, but an already-indexed “I am a nurse” waits for another pass. Use the same exception handling as the existing consolidation enqueue path.

Both round-three P3 findings are closed. A SQLite trigger verified that the savepoint rolls back a partial index insert while preserving the turn. The focused tests passed for repair, forget, deliberately unindexed turns, consolidation, and recall. The changed assertions preserve the intended checks. The seeded tea turn is acceptable for IX1 and IX2’s storage-order checks. The reducer experiments above cover the tap and worker overlap that those rows omit. The checkout remained clean.

SIGN-OFF: REJECTED — Reply indexing still depends on the completion order of unrelated workers.
