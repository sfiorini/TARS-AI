# M5-G5 C3a plan review R6 (Sonnet)

**Round 6 findings, commit 12ec3c4 (changes against 73f07a0, section 3A)**

**Round 5 closure**

| Round 5 point | Status |
|---|---|
| Sonnet P2: "I am now a …" replaces the job | Closed for that form (line 440 and the row at line 479). |
| Sol P2: "remember" against an automatic form in one turn | Closed (line 440 and the row at line 480). |
| P3: summary holds a shortened entry | Closed (line 465). |
| P3: question rule for every name form | Closed (line 443). |
| P3: the risotto row needs a history condition | Closed (line 499). |

**[P2] Line 440: "So 'I now work as X' is the only automatic job form" does not match what is kept, and can be built two ways.**

- **Reason:** the parser that the plan otherwise keeps (`memory_rules.py:212-215`, `_JOB_CHANGE_WORK_RE`) reads more than "I now work as". It also reads "I work as", "I am working as" and "I am now working as".
    - One implementer only deletes the "I am now a" pattern and keeps these.
    - Another narrows the parser to the literal "I now work as".
    - Existing tests expect jobs from "I work as …" (`tests/test_consolidation.py`), and neither the text nor the table says whether that stays.
- **Case:** with "welder" stored, I ran the current parser:

| Sentence | Job stored under the first reading |
|---|---|
| "I am working as a volunteer this weekend." | volunteer this weekend |
| "I'm working as a waiter tonight." | waiter tonight |
| "I work as a team with my brother." | team with my brother |

The first reading therefore still lets an ordinary sentence replace a true job. The second stores nothing from these.

- **Proposed text:** "The only automatic job form is 'I now work as X' (also 'I am now working as X' if wanted, named here). 'I work as …' and 'I am working as …' go, live and in consolidation; 'remember that I work as …' stays."
- **Table row:** welder stored | "I am working as a volunteer this weekend" / "I work as a team with my brother" | live and consolidation | welder stays.
- **If you want to keep "I work as":** say so instead, list the exact forms, and record the cases above as accepted.

**[P3] Line 440: "A 'remember …' in the same turn".**
Today a "remember" counts only when the turn begins with it. "I now work as a welder. Remember that my job is now nurse." gives welder. "As today" covers this, but "a turn that begins with 'remember …'" would be clearer.

**What I checked**
- The diff `73f07a0..12ec3c4`, the full 3A text and table, both round 5 reports and the answer in section 6.
- `memory_rules.py`, the fact path in `consolidate.py`, the live memory write in `core.py`, and the job tests.
- Local parser probes on system Python 3.9, with stand-ins for the imports it lacks.

I found no new problem in how TARS's words are labelled; this diff changes little there. I did not run the test suite, reread `recall.py` for this round, or contact the robot. I changed nothing in the checkout.

SIGN-OFF: REJECTED — one P2: "I now work as X is the only automatic job form" conflicts with the kept parser, so two builds store different jobs, and one lets "I am working as a volunteer this weekend" replace a true job.
