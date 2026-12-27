# M5-G5 C3a plan review R10 (Sonnet)

**Plan review, M5-G5 C3a, round 10 (diff `77a7c68..1312190`, section 3A)**

No P0, P1 or P2 findings.

**Round 9 closure**
- **Sol's P2 and Sonnet's P3 (retry of a remembered name): closed.** [Plan line 443](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/docs/plans/2026-12-25-m5-g5-conversation.md:443) now limits the create-only guard to the automatic name forms. The new table row covers both "my name" and "our name". Both parse as a core `name` fact in today's `parse_remember`, so the expected "Tom / Tom" can be built.

**[P3] Plan line 449 with line 443: "every name form" could be read to include remember sentences.**
- **Reason:** line 449 puts questions out "for every name form, live and in consolidation". Line 443 says the parser is unchanged and live stores what it returns.
- **Case:** `parse_remember` returns name Tom for "Remember that my name is Tom?". A builder could apply the question rule to it and store nothing.
- **Why not P2:** "stays exactly as it is" and step 1 settle it in favour of storing, as today.
- **Proposed text:** "for every automatic name form".

**What I checked**
- **Text:** the diff, section 3A with its outcome table and the review record, and both round 9 reports.
- **Code:** `_declarative_fact`, the consolidation write checks and the weak-name guard, `parse_remember`, `parse_identity`, `identity_is_explicit` and `extract_explicit`.
- **Probe:** I ran the three parsers in memory on ten name sentences. The checkout stayed clean, and I ran no tests.
- **Too strict, but consistent:** "Please remember that my name's Tom" parses as a note, so step 1 makes no name fact from it. Live already behaves this way, and only today's consolidation would set the name. This is acceptable under the brief's rule on refusing too much.
- **Replacing a true fact:** the new sentence lets a retried remembered name replace an older one, as a successful live write would. The same-turn and newer-fact checks still apply, and blocked turns still make no fact.
- **Recall:** the diff does not change it, and I did not reread `recall.py`.

SIGN-OFF: APPROVED — the round 9 point on retrying a remembered name is closed in the text and the table, and only one wording P3 remains.
