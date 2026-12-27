# M5-G5 C3a code review R2 (Sonnet)

**C3a code review, round 2, commit `9725bdf` against `abc1cc9`: approved.** I found no P0, P1 or P2, only four P3s. Paths below are inside the `wt-c2a` checkout.

**Findings**

`[P3]` [memory_rules.py:874](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/memory_rules.py:874): `_bare_word` removes inner dots, so "U.S." becomes the refused word "us".
- **Case:** "I live in the U.S." or "I grew up in the U.S." gives no fact. `abc1cc9` stored "U.S". "I.T." would likewise become "it".
- **Scope:** "US" without dots was already refused before this commit.
- **Fix:** strip only edge punctuation, then cut at the apostrophe. "it," and "that's" are still refused.

`[P3]` [memory.py:752](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/memory.py:752): the nested transaction path does not notice that SQLite has already rolled back the outer transaction (disk full, I/O error).
- **Case:** "I like tea." then "I like coffee." in one chunk, with the second insert hit by `RAISE(ROLLBACK)`. The episode write then commits on its own savepoint and marks turn 1 consolidated, but "tea" is gone for good. I reproduced this with a trigger; I don't know of a realistic way to reach it on the robot.
- **Fix:** if `_txn_depth > 0` and `not conn.in_transaction`, raise before `SAVEPOINT`. Guard `ROLLBACK TO` the same way.

`[P3]` [consolidate.py:435](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/consolidate.py:435): `newer_turn_states` counts a weak name form that could never have replaced a name.
- **Case:** "Stefan" is stored. "My name is Tom." fails to write once, and "I'm Bob" (or "Call me Bob") follows. After the retry the name is still Stefan, so the explicit statement is lost. It needs a failed write first.
- **Fix:** for `name`, count a newer turn only if `identity_is_explicit` or `parse_remember` matches it.

`[P3]` [test_recall.py:881](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/tests/test_recall.py:881) and line 915: the changed assertions pass when there is no turn line at all. The change itself is covered by the work order. It would be tighter to assert the exact outcome for each budget.

**What I checked**
- **Round 1 points:** each P1 and P2 is closed in the paths I traced and probed. That covers summary cutting, speed, the 20-turn row, old-form summaries, the partial write, newer-statement order, summary de-duplication, both-sides fit, names, punctuated values and whole-text matching.
- **Transactions:** a failed episode or mark write rolls back the facts and sends no embed request, and the retry stores both facts. The lock is now held for a whole chunk (about the 50 ms budget plus one turn). I see no deadlock.
- **Old against new, 500 random stores:**
  - The new code had no budget overrun, no broken label or quote, and no TARS text on questions that did not ask for it.
  - The old code had 495 quote violations.
  - Summaries shown by the old code but not the new one appeared only at a 250-character budget.
- **Speed on the laptop, 30 episodes:** median 2 to 11 ms, against 18 to 102 ms on `abc1cc9`.
- **Existing tests:** only the `tests/test_recall.py` changes, which the implementer's report ties to points 5, 6 and 7.
- **Test runs:** the two C3a test files, `test_recall.py` and `test_consolidation.py` all passed. The checkout stayed clean.

**Not run:** the full suite, mypy, ruff, the switch-off mutations, and any Pi gate.

SIGN-OFF: APPROVED — the round 1 P1 and P2 findings are closed and the fixes introduce no blocking defect; four P3 points remain.
