# M5-G5 C3a plan review R3 (Sonnet)

**Plan review R3: M5-G5 C3a, `90ed800..1281f8c`, section 3A**

All the round 2 P2s from both reports are closed or answered by a written rule. One new table row contradicts the code.

### Blocking

**[P2] Line 495 (with 462 and 465): the running-session row can't pass as specified.**
- **Reason:** the row expects "Risotto you said?" to recall TARS's turn. Full-text search needs every word. The new second query covers episodes only, and running-session turns are not episodes.
- **Case:** only TARS's turn "Try a risotto" holds the word. I ran the real `sanitize_fts_query` against FTS5: the search becomes `"Risotto" "you" "said"` and returns 0 hits ("Risotto?" returns 1). Without vector search the turn is never a candidate.
- **Two builds:** one implementer extends the OR query to session turns, another fakes vector search for this row. They behave differently on the robot.
- **Proposed text:** choose one and write it:
  - In line 465: "The second query is for episodes only; running-session turns are found as today." In row 495: "(with a fake vector search that returns TARS's turn)".
  - Or in line 465: "The same second query also finds the running session's turns when it gives none of them." The test already decides whether TARS's turns are shown.

### Non-blocking

- **[P3] Lines 446 and 456, a capitalised non-place:** "I moved to Linux" or "I moved to Google" still replaces location Dallas. The capital-letter rule can't catch these. The old value stays in history and "remember that my location is …" repairs it. Add: "Accepted: a capitalised non-place after 'I moved to' is taken as a place."
- **[P3] Line 456, "names have at most three words":** it is unclear whether place names count. "I live in Salt Lake City, Utah" is stored by one reading and refused by the other. Say "REL and PET names have at most three words".
- **[P3] Line 465, filler words in the second query:** "just", "ever", "already", "earlier" and "tars" are not stopwords. "What did you just recommend?" therefore searches episodes for "just" and can show unrelated TARS entries. Add these words to the removed list.
- **[P3] Line 465, "When it gives no episode":** say whether this is counted before or after empty episodes are dropped. "After" is what row 494 suggests. "Own place in the ranking after the first" is also unclear; say "ranked as its own source".
- **[P3] Line 464, old-form summary:** today the refresh returns early when no new turn was compacted. Say "rebuilt at the next refresh, with or without new turns", or a recall in between shows the old unfiltered text.

### What I checked
- Both round 2 reports and the section 6 answer.
- The diff and the full 3A text with its table.
- `consolidate.py`, the parsers in `memory_rules.py`, `openings.py`, the recall assembly, the memory phase and summary refresh in `core.py`, and the fact, summary and full-text writers and readers in `memory.py`.
- One in-memory probe of the search and content-word functions.

I did not run the test suite, try the new forms (they are not built yet) or contact the robot. I changed nothing in the checkout.

SIGN-OFF: REJECTED — one P2: the running-session row "Risotto you said?" cannot be met with the specified retrieval and would be built two ways; a one-line text fix closes it.
