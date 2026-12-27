# M5-G5 C3b code review R1 (Sonnet)

Review of `d5dad5b` (diff `df39111..d5dad5b`), round 1. Two findings block.

**[P1] A forgotten fact can come back when consolidation is running** (`src/tarsos/consolidate.py:580` in `process_window`; `read_turn_facts` has no re-check)
- **Reason:** `run_consolidation` takes a snapshot of the unread turns and then works chunk by chunk, releasing the store lock between chunks. A forget request reads the same turns in that gap. Consolidation still holds `facts_read=False` for them and reads them a second time. The "same source turn" check does not protect a turn that was only a repeat, because it wrote no row.
- **Case (reproduced with the real store):**
  1. "I like tea." is stored as a fact.
  2. A later "I like tea." is unread, and consolidation has it in its snapshot.
  3. Between two chunks: "Forget that I like tea", then yes. TARS says it removed the fact (`forget_facts` returned 1).
  4. Consolidation continues and stores `likes tea` again, with the second turn as its source.
- **Also:** "I live in Dallas" said twice should fail the same way (from the code; I did not run it).
- **Contract:** this breaks the row "consolidation runs between question and yes / during the write … nothing comes back". FG16 runs the two one after the other, so it cannot see it.
- **Reach:** a run keeps going after the owner starts talking (up to 500 turns), so the window is narrow but real.
- **Fix:** inside `read_turn_facts`' transaction, re-read `facts_read` from the database and return if it is already 1. Add a test that runs the forget from the `sleep=` hook with `chunk_budget_ms=0`.

**[P2] Likes and dislikes that differ only by "the", "a" or "an" stand side by side** (`src/tarsos/memory.py`, `_opposite_decision_locked`, the `_same_text(str(row["value"]), value)` filter)
- **Reason:** 3B.2 says "equal value (as for duplicates)". Duplicates use `normalize_fact_value`, which drops a leading article. `_same_text` does not. The remember form keeps "the", and the statement forms remove it.
- **Case (reproduced):** "Remember that I don't like the Beatles." stores `dislike "the Beatles"`. Then "I like the Beatles." and consolidation store `likes "Beatles"`, and both are active. The remembered dislike was meant to block that like.
- **Reverse order:** with `likes Beatles` stored first, the remember request does not end it.
- **Fix:** compare with `normalize_fact_value` there. Use the same rule, and job/occupation and dislike/dislikes as one property, for the equal facts ended in `forget_facts`. Add rows for both orders.

**[P3] Some statements with the name miss the name reply** (`src/tarsos/memory_dialog.py`, `_NAME_RE`)
- "Forget that our name is Stefano" answers "I have no saved fact like that".
- "Forget that my name's Stefano" goes to the model.
- Nothing changes in either case.
- **Fix:** treat a statement that `parse_remember` reads as `name`, and "my name's", as the name form.

**[P3] Forget-dialogue turns are stored in two transactions** (`src/tarsos/core.py`, `_persist_turn_row` with `indexed=False`)
- If consolidation takes its snapshot between `add_turn` and `mark_turns_consolidated`, the turn has no index row, so `inactive_turn_ids` does not exclude it. Its text could then enter an episode.
- **Fix:** do both in one `store.transaction()`.

**[P3] The wrong answer can be switched off** (`src/tarsos/memory.py`, `forget_facts`, the "next assistant turn" query)
- If the source turn got no answer (tapped or failed), the next exchange's reply loses its index row.
- **Fix:** stop at the next user turn of the session.

**What I checked**
- The diff of `core.py`, `memory.py`, `consolidate.py`, `memory_dialog.py`, `gate.py`, `memory_rules.py` and `persona.py` against 3B and its base sections.
- The held question across taps, new wakes and turn replacement; the guarded writes for forget and name; history clearing, summaries and episode rebuilds; the v7 and v8 migrations.
- The merges: I found nothing lost from the reminders or memory parts. The only dropped code is the weak-name logic in consolidation, which 3B.1 makes unnecessary.
- Probes outside the checkout. Reading 1,000 unread turns took 0.63 s on the laptop; I did not measure the Pi.
- `tests/test_m5g5c3b_outcomes.py`, `tests/test_m5g5c3b_fixes1.py` and `tests/test_m5g5c3b_guards.py` pass. I did not run the full suite, mypy or ruff. I changed nothing in the checkout.

SIGN-OFF: REJECTED — a forgotten fact can be written back by a concurrent consolidation run (P1), and the opposites rule misses values that differ only by an article (P2).
