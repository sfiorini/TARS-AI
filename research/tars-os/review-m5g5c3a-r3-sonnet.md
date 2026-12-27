# M5-G5 C3a code review R3 (Sonnet)

Round 3 review of `9725bdf..7739977`: I found no P0, P1 or P2. All seven round-2 fixes close their finding, and I saw no blocking regression.

**Findings**

`[P3]` [consolidate.py:511](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/consolidate.py:511): two weak names still depend on retry order. This also happens at `9725bdf`.
- **Case:** no name is stored, "Call me Carl" fails to write once, and "I am Dave" follows. After the retry the name is Dave. Read in the normal order it is Carl.
- **Reach:** it needs a failed write and two weak forms, and both names are ones the owner said.
- **Fix:** none needed now.

`[P3]` [memory_turns.py:30](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/memory_turns.py:30): the single character "…" does not end a sentence, though "..." does.
- **Case:** with a stored TARS turn "You have eight cars", the question "How are you… Said another way, how many cars do I have?" still counts as asking for TARS's words. The reply is then shown, labelled `TARS:`.
- **Reach:** mostly typed text, so a constructed case.
- **Fix:** add `…` to the break class.

**What I checked**
- **Name order on retry:** I ran all ordered pairs and triples of explicit, weak, remembered and two-form turns, with and without a stored name, with one or two failed writes.
  - 266 cases differed from normal-order reading at `9725bdf`, and 2 differ now (the weak-only pair above).
  - None is new.
  - A name edited on the memory page has no source turn, so the weak-name exemption does not apply to it.
- **Nested transaction:** with a `RAISE(ROLLBACK)` trigger held for 1 to 4 runs and then removed, all four facts were stored every time. `9725bdf` lost one or two.
- **Refused words:** old against new on about 45 values. The changes are the intended ones: "U.S." and "I.T." are accepted, and words joined by a comma, slash, dot or dash are now checked separately. Accepted values keep their spelling.
- **Summary:**
  - The old writer on `main` always starts with the old head, so it cannot produce the new one.
  - The longer head is counted in the 600-character cap.
- **Recall, old against new:** 2250 calls on random stores.
  - No budget overrun, broken quote or unasked TARS text in the summary line.
  - Only 2 calls differed, both at budget 400, where the new code shows a summary the old one left out. Non-summary lines were identical.
  - Laptop p99 was about 0.6 ms in both, on small stores.
- **TARS's words:** I found no path that shows them without a label. The only one that shows them unasked is the "…" case above.
- **Existing tests:** beyond the two named assertions in `tests/test_recall.py`, the only edits I saw are summary-head fixtures in `test_recall.py`, `test_memory_api.py` and the properties file, which follow the new head.
- **Test runs:** `test_memory_api.py`, `test_recall.py`, `test_consolidation.py` and both C3a test files each exited 0. The checkout stayed clean.

**Not run:** the full suite, mypy, ruff, the switch-off mutations and any Pi gate.

SIGN-OFF: APPROVED — the round-2 findings are closed and the fixes add no blocking defect; two P3 points remain.
