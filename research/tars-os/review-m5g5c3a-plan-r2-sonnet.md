# M5-G5 C3a plan review R2 (Sonnet)

Review done; writing up the findings now.

**Round 2 plan review of `90ed800`, section 3A**

**Round 1:** the live path for blocked turns, the "My job is welder" row, sentences about other people, the "is now" form, processing order, shortened labels, empty episodes and the bad row (removed by hand) are closed or safely decided. Finding what only TARS said in an earlier session is not closed (first finding below). The new statement forms also let junk replace real facts.

### Blocking

**[P2] Lines 465, 485–488: the episode retrieval claim is false about the code.**
- **Reason:** `sanitize_fts_query` requires every word of the question, with no stopwords removed. Without vector search, a natural question does not find the episode.
- **Case:** I ran it. After "What should I cook?" / "Try a risotto", both "What did you tell me about risotto?" and "Do I like risotto?" return nothing; only "Risotto?" hits. "How many cars do I have?" and "What did you say about my cars?" also return nothing. So rows 486, 487 and the second half of 488 cannot go green as written. Row 485 cannot show the User entry.
- **Two builds:** one implementer changes the search, another changes the rows or fakes an embedder.
- **Proposed text:** "Episode candidates also come from a second full-text query: the question's content words (`_content_tokens`), joined with OR, episodes only. The episode rows run without vector search." If you prefer not to change retrieval, replace line 465 with "found by vector search, or by full text only when every word matches", and state that the rows use a fake embedder.

**[P2] Lines 445–446, 456–457: ordinary sentences replace the location or hometown.**
- **Reason:** both now hold one value, and V is almost any one to six words.
- **Case:** with Dallas stored:
  - "I live in an apartment" gives location "apartment".
  - "I live in Dallas with my wife" gives "Dallas with my wife".
  - "I moved to Austin last year" gives "Austin last year".
  - "I live in Dallas right now" gives "Dallas right".

  Each one supersedes the real value. Today local rules never write a location.
- **Proposed text:** "For location and hometown, every word of V begins with a capital letter (one comma allowed, as in Dallas, Texas); a leading 'the' is dropped first." Add the apartment and "with my wife" rows.

**[P2] Line 448: the birthday form accepts any words and overwrites a core fact.**
- **Reason:** birthday is core and holds one value.
- **Case:** "My birthday is tomorrow", "My birthday is coming up" or "My birthday is on Friday" replaces "March 3" in the always-shown profile.
- **Proposed text:** "V must be a date: a month name with a day (optional year), or a numeric date. Anything else makes no fact."

**[P2] Line 441: splitting at every full stop cuts place names.**
- **Case:** "I live in St. Louis" or "I moved to Ft. Worth" splits after the abbreviation. The first piece has the full form, so location becomes "St" or "Ft" and replaces the real one. The capital-letter rule above does not stop this.
- **Proposed text:** "No split after St., Mt., Ft. or Dr." Add one row.

### Non-blocking

- **[P3] Line 457, several facts per turn:** the existing guard `any(f.source_turn_id == turn.id ...)` drops the second fact of the same property. "I like tea. I like coffee." would store only tea. The stale guard (`>= turn.id`) also makes the first of two locations in one turn win. Say "within one turn every sentence counts, and the last wins for a one-value property", and add a row.
- **[P3] Line 456, articles:** "without a, an, the at its start" can mean strip the article or refuse the value ("I like the Beatles"). Say which.
- **[P3] Lines 451, 456, pronouns:** "I love you too" and "I love you, TARS" pass, because "you" is refused only when it is the whole of V. Refuse a V that begins with a pronoun.
- **[P3] Lines 451–452, contradictions:** "I like mushrooms" followed by "I don't like mushrooms" leaves both facts active. A newer one could close the opposite one, or this can be left to C3b.
- **[P3] Line 463, shared words:** say whether this means equal words or `_token_matches` ("car" and "cars").
- **[P3] Line 461, guests:** a turn blocked as mismatch is still labelled `User:`, as unlabelled as today. `Someone else:` would be safer.
- **[P3] Lines 438, 484, the switch:** `llm_consolidation` defaults to true. Say whether the log line appears for the default or only when the variable is set.

**Checked:** section 3A and its context, `consolidate.py`, the recall assembly and FTS query, the summary refresh and memory phase in `core.py`, the parsers in `memory_rules.py`, `openings.py`, the store writers, and where the proposer is used in tests. I ran small in-memory probes with full-text search only (no sqlite-vec) on a temporary Python 3.13 through `uv`, which downloaded Python and numpy. I did not run the test suite, check the robot counts or change the checkout.

SIGN-OFF: REJECTED — four P2s: the full-text retrieval claim and its table rows are false about the code, and the location/hometown, birthday and sentence-splitting rules let ordinary sentences replace real facts.
