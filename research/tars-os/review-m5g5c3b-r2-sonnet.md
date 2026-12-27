# M5-G5 C3b code review R2 (Sonnet)

Code review of `a3492d3` (diff from `d5dad5b`), round 2. Three findings block, and all three were introduced by the round 1 fixes. Paths are in the `wt-c3b` checkout.

**[P1] Two contrasting sentences in one turn now leave no active fact** ([consolidate.py:360](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/consolidate.py:360), snapshot taken at 322-326)
- **Reason:** `active` now comes from the snapshot taken before the turn's writes. Before, it was read fresh for each sentence. A fact that an earlier sentence of the same turn ended still looks active to the next one.
- **Case (run on both commits):**
  - `likes tea` is stored, then the owner says "I don't like tea. I like tea."
  - The first sentence writes `dislikes tea` and ends `likes tea`.
  - The second sees the ended like as a duplicate, writes nothing, and ends the dislike with the dead row as successor.
- **Result:** there is no active like or dislike, and nobody was asked. `d5dad5b` ends with `likes tea` active. The forget request's reader (`read_unread_turns`) gives the same result.
- **Also:** a stored dislike followed by "I like tea. I don't like tea." takes the same path, from the code.
- **Fix:** keep the snapshot for the temporal checks only. Read `active` again for each candidate with `store.facts_for_property(entity_id, aliases)`, keeping those with `valid_to is None`. Add this row as a test.

**[P2] One turn now writes duplicate facts** (same line)
- **Case (run):** "I like tea. I love tea." stores two active `likes tea` rows. "I like the Beatles. I like Beatles." stores two `likes Beatles` rows. `d5dad5b` stores one in each case.
- **Result:** the memory page shows the same fact twice, against "a repeat writes nothing". The report's note D3 says the old code had the same snapshot, but it did not for this check.
- **Fix:** the same as above.

**[P2] The opposite index misses turns that arrive during a consolidation run** ([consolidate.py:450](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/consolidate.py:450); `OppositeIndex`, [memory_rules.py:1031](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/memory_rules.py:1031))
- **Reason:** the index is built once at the start of the run. The old code queried the newer turns again for each candidate, and the run releases the lock between chunks.
- **Case (run with `chunk_budget_ms=0` and the `sleep=` hook):**
  - `likes tea` is stored, and "I don't like tea." is still unread.
  - Between two chunks the owner says "I like tea."
  - The older turn writes `dislikes tea` and ends `likes tea`.
- **Result:** until the next run, TARS holds the opposite of what the owner just said. The next run repairs it but leaves an extra ended dislike in history. `d5dad5b` keeps `likes tea` throughout. This breaks "An older turn whose opposite was said later writes nothing."
- **Fix:** remember the highest turn id the index has parsed, and add any newer user turns before each `newer_opposite` answer. Each turn is still parsed only once.

**[P3] Smaller points**
- **Test coverage:** FG45 no longer replaces the turn. It calls `_memory_before_turn` from a second thread instead, so the plan row "the turn is replaced after the guard has passed; the new turn asks the model" has no end-to-end test. `_install_after` is now unused by any row. Keep the old row next to the new one.
- **Reading bound:** the 3 s clock includes building the index ([consolidate.py:397-402](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/consolidate.py:397)). If parsing alone ever took over 3 s, each request would stop before the first turn and make no progress. This would need a very large backlog. Always read at least one turn.
- **Deleted turn:** `turn_facts_read` returns False for a deleted row, so a run could still read a deleted turn from its snapshot. It takes a forget and a memory-page delete during one run. Returning early when the row is gone closes it.

**Round 1 findings**
- **Closed:**
  - a forgotten fact coming back through consolidation
  - the dialogue turn and its mark
  - the answer lookup
  - the rename of a re-entered row
  - article-insensitive comparison
  - form (c) with another speaker
  - the name forms
  - stale vectors
- **Closed, with the problems above:** turn order for opposites, and backlog time.
- **Accepted by decision:** "Forget that I hate reminders".

**What I checked**
- The source and test diffs against 3B, and the two round 1 reports.
- Probes outside the checkout, run on both commits.
- These test files pass: `test_m5g5c3b_fixes2`, `test_m5g5c3b_outcomes`, `test_m5g5c3b_fixes1`, `test_m5g5c3b_guards`, `test_m5g5c3a_outcomes`, `test_consolidation` and `test_recall`.
- I did not run the full suite, mypy or ruff, did not time the backlog, and did not test an old database. I changed nothing in the checkout.

SIGN-OFF: REJECTED — reading facts from the pre-turn snapshot can leave a like or dislike ended with nothing in its place (P1) and writes duplicates, and the once-built opposite index ignores newer statements said during a run.
