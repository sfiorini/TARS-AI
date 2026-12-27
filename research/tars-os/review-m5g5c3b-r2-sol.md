# M5-G5 C3b code review R2 (Sol)

[P1] Consolidation can end a newer like. [consolidate.py:450](</private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/consolidate.py:450>)  
I reproduced this with an unread “Remember that I don’t like tea.” Between consolidation chunks, “Remember that my likes is tea” saved `likes=tea` live. Consolidation resumed with its old index, ended the newer like, and saved the older dislike. Refresh the index incrementally inside each chunk’s transaction, and check turn order before applying remembered-dislike priority in the write.

[P2] An ordinary indexed turn can permanently miss its episode. [consolidate.py:511](</private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/consolidate.py:511>)  
I ran consolidation between the turn insert and index upsert for “I discussed the museum exhibit.” Consolidation marked the turn complete without an episode. The index upsert then succeeded, but the next run had nothing to process. Commit the ordinary turn and its index row together, or defer consolidation until indexing completes.

[P2] The three-second deadline misses an overrun on the final unread turn. [consolidate.py:405](</private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/consolidate.py:405>)  
With a fake clock, the only unread “I like tea” finished at 3.2 seconds and the reader returned success. The forget flow can ask its question where the work order requires the memory-read failure reply. Check the deadline after preparation and after each completed turn, including the final one. Keep completed turns marked as read.

[P2] Reading distinct values of one property still scales quadratically. [consolidate.py:325](</private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/consolidate.py:325>)  
In an in-memory laptop probe with the deadline raised for measurement, 500, 1,000, and 2,000 distinct “I like tea N” turns took 0.80, 3.21, and 13.08 seconds. Each turn rereads the growing `likes` set, and the opposite check scans it again. Use indexed lookups by normalized value and source turn, or maintain transaction-aware lookup state across the backlog.

[P2] FG45 no longer tests replacing the turn after the guard passes. [test_m5g5c3b_outcomes.py:795](</private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/tests/test_m5g5c3b_outcomes.py:795>)  
The barrier starts a direct memory read while the write is open. The real tap and full model request run after the forget reply. This misses the required case where a tap replaces the confirming turn while the write is open. Drive the replacement through the reducer while holding the transaction, then assert that the full next model request waits for commit and contains no `tea`.

I checked the round-one fixes, savepoints, legacy schema opens, vector invalidation, and recall. All 652 tests across eight targeted files passed. The checkout stayed clean.

SIGN-OFF: REJECTED — A stale consolidation index can end a newer fact, and the episode, deadline, backlog, and FG45 fixes still have gaps.
