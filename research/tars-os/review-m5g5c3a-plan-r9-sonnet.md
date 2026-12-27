# M5-G5 C3a plan review R9 (Sonnet)

**Plan review, M5-G5 C3a, round 9 (diff `b99c15c..77a7c68`, section 3A)**

No P0, P1 or P2 findings.

**Round 8 closure**
- **Sol P2, which remembered facts consolidation retries: closed.** Step 1 names every core fact (name, age, birthday, job, standing preferences) and excludes the rest. This matches `_declarative_fact` (`consolidate.py:175-177`) and `CORE_PROFILE_PREDICATES`, and the new teacher row tests it.
- **Sol P2, "remember to …" followed by a name: closed.** Step 2 makes no automatic fact on either path. It matches the early return in `extract_explicit`. The consolidation side is a change from today, and the new table row covers it.
- **Sonnet's three P3s: closed** (retry wording, the rest-of-turn value, the documentation mentions).

**[P3] Plan line 444 (step 1) with line 448: the retry of a remembered name can be lost to the weak-name check.**
- **Reason:** consolidation skips a name fact when `identity_is_explicit(turn.text)` is false and a name already exists. That function searches for "my name is" anywhere in the turn. If a builder anchors the same pattern to a sentence start for line 448, "Remember that my name is Tom" stops counting as explicit.
- **Case:** Stefan is stored, the owner says "Remember that my name is Tom", and the live write fails. A builder who leaves that check on the retry path keeps Stefan.
- **Why not P2:** step 1 already says name is retried, under only the duplicate and newer-fact checks, so the intended result is Tom.
- **Proposed text:** add to step 1: "The weak-name check does not apply to a name that `parse_remember` returns." Optionally add a table row like the teacher one, for a name.

**What I checked**
- **Text:** the diff, section 3A with its outcome table, and both round 8 reports.
- **Code:** `parse_remember`, the `_REMEMBER_TO_RE` branch in `extract_explicit`, `_declarative_fact`, the consolidation write checks, `identity_is_explicit`, and the live memory phase in `core.py`.
- **Order and table:** I found no contradiction between the three steps, the blocked-turn rule, the table rows and the code. The job rows still hold, because the parser returns early when a job value is refused.
- **Replacing a true fact:** the one case left in this diff is a remembered value that takes the rest of the turn. It is a written, accepted decision, and the note reads the value back.
- **Recall:** this diff does not change it, and I did not reread `recall.py`.
- **Not run:** no tests or parser probes. Parser behaviour comes from reading the code. I changed nothing.

SIGN-OFF: APPROVED — both round 8 P2s are closed by the numbered order for "remember", and only one P3 remains on the retry of a remembered name.
