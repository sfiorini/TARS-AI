# M5-G5 C3a plan review R7 (Sonnet)

**Round 7 plan review: C3a, draft 7 (diff `12ec3c4..697bd24`)**

**Round 6 closure**
- **Sonnet P2 (which job forms stay): mostly closed.** Line 440 now names one form, and row 479 tests "I work as a team" and "I am working as a waiter tonight". One gap on X remains, below.
- **Sol P2 (order of "remember" and an automatic form): closed.** "Begins with" is stated, and row 480 covers both orders.
- **Sonnet P3 (wording of "remember"): closed.**

**[P2] Line 440: it does not say whether the X limits apply to the sentence's own words or to the trimmed job.**

- **Reason:** "today's job check" in the code is `clean_job_value` (`memory_rules.py:333`). It does not only accept or refuse. It first cuts at a comma, at "but" or "because", and at an "and …" clause. The plan also lists "at most four words" and the excluded words.
    - **Build A** keeps the current `value = clean_job_value(...)` and applies the new limits to `value`.
    - **Build B** applies the limits to everything after "I now work as", as "the whole sentence is …" suggests.
- **Case, welder stored:**

| Sentence | Build A | Build B |
|---|---|---|
| "I now work as a volunteer, just for today." | volunteer (replaces welder) | no fact ("for", "today") |
| "I now work as a waiter, but only tonight." | waiter | no fact |
| "I now work as a nurse and love working with kids." | nurse | no fact |

I ran `clean_job_value` on these three endings, with stand-ins for imports that system Python 3.9 lacks. It returned "volunteer", "waiter" and "nurse". Build A therefore lets an ordinary sentence replace a true job. No table row tells the two builds apart, because nothing gets trimmed in "a volunteer this weekend".

- **Proposed text:** "X is everything after 'I now work as' up to the end of the sentence, without its final . ! ;. The word limit and the excluded words are checked on this whole X, before anything is cut. X with a comma, colon, 'and', 'but' or 'because' makes no fact. Then today's job check applies."
    - This also refuses titles such as "health and care worker". That is acceptable, since "remember that …" still stores them.
- **Table row:** add "I now work as a volunteer, just for today" to row 479 (welder stays).

**[P3] Line 440: "begins with" could be read with or without the natural openings.**
- Today's parser allows only "please" before "remember". "Okay, remember that my job is now welder" is not parsed.
- "As today" settles it, but the rest of 3A.1 works "after the natural openings".
- **Proposed text:** "begins (only 'please' may stand before it)".

**[P3] Line 440: "at most four words after a, an or the" can read as if the article were required.**
- **Case:** "I now work as tech lead."
- **Proposed text:** "X, not counting a leading a, an or the, has at most four words."

**What I checked**
- The diff, section 3A with its table, both round 6 reports and the answer in section 6.
- The job, remember and identity rules in `memory_rules.py`, the fact path in `consolidate.py`, the live memory phase in `core.py`, `openings.py`, and the job tests in `tests/test_consolidation.py`.
- Parser probes: "remember" first gives welder, and "remember" second is not parsed, so row 480 matches today's parser.

This diff does not touch recall or speaker labels, and I did not reread `recall.py`. I did not run the test suite or contact the robot, and I changed nothing in the checkout.

SIGN-OFF: REJECTED — one P2: the new limits on X can be applied to the trimmed job or to the whole sentence, and the trimmed reading lets "I now work as a volunteer, just for today" replace a true job.
