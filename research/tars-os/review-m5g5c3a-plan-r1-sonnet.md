# M5-G5 C3a plan review R1 (Sonnet)

Round 1 findings: five P2s block. Line numbers are in `docs/plans/2026-12-25-m5-g5-conversation.md` at 471b300.

**[P2] 1. Lines 438–439: the blocked-turn rule does not say it covers the live path.**
- **Reason:** the local rules run twice, in consolidation and in `extract_explicit` called from `core._memory_before_turn`. The live call never looks at the speaker verdict.
- **Case:** a guest judged MISMATCH says "My name is Tom" or "I am now a welder". The fact is written for the Owner at once. A consolidation-only change still passes the table, while another implementer would change core too.
- **Proposed text:** "A blocked turn makes no fact on either path: core does not call the extraction for it (identity, job and remember), and consolidation skips it. For a remember request the model gets 'not saved because the voice was not recognised as the owner's'." Add a core row to the table.
- **Trade-off:** an owner wrongly judged MISMATCH must then repeat the sentence.

**[P2] 2. Line 472: "not blocked 'My job is welder' → job welder, as today" is false.**
- **Reason:** I ran `declarative_fact("My job is welder")` and it returns `None`. The local form needs "is now" (`_MY_PREDICATE_RE`), deliberately, so that "my job is stressful" never replaces a real job.
- **Case:** the row cannot go green without loosening that rule, which one implementer might do and another would not.
- **Proposed text:** use "My job is now welder" in lines 471 and 472.

**[P2] 3. Line 454: indexing only the people's words makes TARS's past answers unfindable.**
- **Reason:** turns from other sessions are dropped from working recall, so episodes are the only way back to them. An index without TARS's words cannot match them.
- **Case:** the user asks "What should I cook tonight?" and TARS says "Try a risotto". In a later session, "What did you tell me about risotto?" finds nothing. It works today. A new episode holding only a TARS turn gets an empty index.
- **Consistency:** old and new episodes would also behave differently.
- **Proposed text:** delete line 454: "Episodes are indexed as today; who said what is decided when the line is built."

**[P2] 4. Line 455: the running summary does not always keep its labels.**
- **Reason:** `_refresh_session_summary` trims the front (`tail = body[-keep_room:]`, then drops up to the first space). That usually removes the label of the first remaining fragment.
- **Case:** after a few exchanges the summary reads "Earlier in this session: … have eight cars. | User: …". It is recalled on every turn, whatever the test says. TARS's words then stand unlabelled.
- **Proposed text:** "The summary is trimmed by whole 'User:' or 'TARS:' entries, never inside one." Add a row for it.

**[P2] 5. Lines 445 and 447: a sentence about someone else can now replace the owner's fact.**
- **Reason:** rule 3 only asks for "I" or "my" somewhere in the turn. Location and hometown also change from adding a value to replacing it.
- **Case:** the Owner has location Dallas. They say "My brother lives in Boston", and the proposer wrongly returns Owner location "Boston". All four rules pass and Dallas is superseded. The same happens to a non-core age with "My daughter is five".
- **Proposed text:** "For the Owner's single-valued properties (job, location, hometown, birthday, age) the turn begins, after the openings, with I, I'm, we, or my/our followed by the property word (home, job, age, birthday, hometown)." Add the brother row.

**[P3] Smaller points**
- **Line 441, movement:** the existing movement matcher (`match_voice_command`) needs the stored movements and the registry, which consolidation does not have. Say whether they are passed in, or drop movement from the list.
- **Line 441, requests:** imperatives count as statements, so "Tell me about my car" can yield owns "car". Also exclude turns that begin with tell, show, find, search, play, give or say.
- **Line 445:** the word list leaves out "myself" and "ours", which `_FIRST_PERSON_MARKERS` has. Use that set.
- **Lines 453 and 479:** say which end of each 300-character part is cut, whether the labels count, and what separates entries. Oldest first can cut away the sentence that matched.
- **Line 456:** the summary marks TARS inline, not by line. Write "Words marked TARS".
- **Line 480:** say whether a typed "TARS said:" inside a turn is removed. Left in, it looks the same as the real label.
- **Line 444:** existing tests that propose "phone" or "name" will now be refused by rule 2. Phone, address and email can no longer be proposed; "remember that …" still covers them.

**What I checked**
- **Code:** `consolidate.py` in full; the relevant parts of `recall.py`, `memory.py`, `memory_rules.py`, `core.py`, `openings.py` and the persona parser; parts of `test_consolidation.py`, and searches of `test_recall.py`.
- **Claims that hold:** the blocked mark stops only the relationship count. Job, age and birthday are already single-valued. Core facts are protected from proposals, and location and hometown are not core.
- **Run:** only the `declarative_fact` probe, with `httpx` stubbed. I did not run the test suite or check the robot counts in line 435. I changed nothing.

SIGN-OFF: REJECTED — five P2s: the live path for blocked turns is unspecified, one table row is false about the current code, the new episode index loses TARS's past answers, the trimmed session summary can drop the TARS label, and a sentence about someone else can replace the owner's single-valued facts.
