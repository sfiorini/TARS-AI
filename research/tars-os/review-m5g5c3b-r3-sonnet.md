# C3b code review R3 (Sonnet)

I found no P0, P1 or P2 problems in `0042e45`. There are two P3 notes, both after a failed index write, and neither blocks.

**Findings**

**[P3] A failed index write now loses the whole turn** ([core.py:1675](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/core.py:1675), comment at 1686)
- **Reason:** the turn and its index row are now one write, so an index failure rolls the turn back too. The work order asked for one write. The comment "a failed index or queue step … never undoes … the turn" is now only true for the queue step.
- **Failure case (from the code, constructed):** the index write fails on "I like tea". No turn is stored and no interaction is recorded. A following "Forget that." then looks at the turn before. It still names the fact and needs a yes.
- **Fix:** correct the comment. If the turn should survive, use a savepoint around the index step and repair the row later.

**[P3] A turn that already has no index row is never consolidated** ([memory.py:2644](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/memory.py:2644))
- **Reason:** nothing creates a missing row later. The implementer's "when the row is written, the next run makes its episode" therefore never happens.
- **Failure case:** an earlier index write failed and left an unconsolidated turn "I live in Austin." Consolidation now never reads its fact, although `a3492d3` did. Only a forget request reads it.
- **Fix:** create missing rows for unconsolidated turns at start-up, or read their facts and leave them out of the episode.

**What I checked**
- **Round 2 P1 and P2 points:**
  - Two sentences in one turn, including duplicates, are closed.
  - Statements arriving during consolidation are closed, both in the index and in the write.
  - The episode gap between the turn and its index row is closed.
  - A late last turn and quadratic growth are answered by the written decisions, which I consider safe enough.
  - FG45b covers replacing the turn after the guard has passed, and FG45 is kept.
- **Order permutations:** I ran my own test outside the checkout: 16,128 cases of two and three turns.
  - It covered like, dislike, remember and two-sentence turns, live writes succeeding or failing, and a stored like, dislike or remembered dislike beforehand.
  - Readings were at the end, after each turn, with turns arriving between chunks, and through the forget reader.
  - `0042e45` had no mismatches. The same test against `a3492d3` did find mismatches, so it detects the old bugs.
  - It did not cover a consolidation read that fails once and is retried. I checked that from the code only.
- **Location:** the diff does not change the outcome for single values, judged from the code.
- **Other paths:** a turn deleted since the snapshot, the reading bound, and blocked turns and embedding queueing with the single write look right. I saw no new way to change or end a fact or name without a yes, or to bring back a forgotten one.
- **Changed tests:** the only looser check is the 500-turn limit, 1.0 s to 1.5 s, which the brief's decision allows. The added index rows in `test_memory_core.py` match how live turns are stored.
- **Test files run, all passing:** `test_m5g5c3b_fixes1`, `fixes2`, `fixes3`, `outcomes` and `guards`, `test_m5g5c3a_outcomes`, `test_consolidation`, `test_memory_core` and `test_recall`.
- **Not run:** the full suite, mypy and ruff. I changed nothing in the checkout.

SIGN-OFF: APPROVED — the round 2 P1 and P2 points are closed or covered by written decisions, and only two P3 notes about failed index writes remain.
