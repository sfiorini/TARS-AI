# C3b code review R4 (Sonnet)

**Round 4 review of `f18954d` (diff `0042e45..f18954d`): no P0, P1 or P2.**

**Findings**

**[P3] While the index write keeps failing, consolidation starts again at every check**
- **Where:** [core.py:2115](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/core.py:2115) and [consolidate.py:450](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/consolidate.py:450).
- **Reason:** the trigger now counts turns without a row. When the repair fails, such a turn stays in the backlog, and the idle condition stays true.
- **Failure case:** "I like tea." is stored without a row and every index write fails. After 10 idle minutes, each 30 s check runs consolidation again. Each run logs the traceback and "0 turns consolidated" until the write works. Nothing is lost or said wrongly. I confirmed that the backlog stays at 1 across runs; the 30 s repetition comes from reading the code.
- **Fix, optional:** after a failed repair, don't count row-less turns in the trigger for some longer interval.

**Round 3 points**
- **P2 (Sol):** closed for both failure shapes.
  - If only the index write fails, the user turn stays, so turn order holds.
  - If the whole user turn fails, its reply has no row and is not treated as the answer to the turn before.
- **P3, turn lost on a failed index write:** closed by the savepoint, and the comment is corrected.
- **P3, row-less turn never consolidated:** closed by the repair and the new trigger.

**What else I checked**
- **Savepoint:** I forced real SQLite trigger failures outside the checkout.
  - With `ABORT` and `FAIL`, the turn is kept without a row. It gets its row, fact and episode once the write works.
  - With `ROLLBACK`, the whole write raises, nothing is stored, and the connection is left clean.
- **Turns without a row on purpose:** they are marked consolidated in the same transaction, so the repair never selects them.
- **Recall after forget:**
  - A switched-off turn gets an inactive row, so the repair cannot bring it back.
  - A reply whose index write failed is still switched off.
  - I found no path that switches off an unrelated turn.
- **Unstored-user-turn flag:** a late reply from the previous turn could in theory clear it first. That needs a failed user write inside a very narrow tap window, and I see no way it makes a forget hide an unrelated turn. I don't count it as a finding.
- **Changed tests:**
  - The fixes3 test follows the new repair rule.
  - The fixes2 fixture now uses the real on-purpose path. Its episode check is easier to pass, but the summary exclusion is still tested.
  - The `test_memory_core` change only moves the gate to the new method.
- **IX1 and IX2:** the deviation is acceptable. A stored user row with no answer is the state that "tap before the answer" leaves, and the Dallas turn, the forget and the yes still go through the reducer.
- **Test runs:** `test_m5g5c3b_fixes1` to `fixes4`, `test_m5g5c3b_outcomes`, `test_consolidation` and `test_memory_core` all passed, and the checkout stayed clean.
- **Not run:** the full suite, mypy, ruff and the implementer's switch-off runs.

SIGN-OFF: APPROVED — the round 3 P2 and both P3 are closed, and the only new note is a P3 about repeated runs while the index write keeps failing.
