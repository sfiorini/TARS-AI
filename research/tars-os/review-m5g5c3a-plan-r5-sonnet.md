# M5-G5 C3a plan review R5 (Sonnet)

**Round 5 plan review of `73f07a0`, section 3A**

The round 4 points are closed. One P2 remains, and it is the same kind of fault as the "job is now" form you just removed.

**Round 4 closure**

| Round 4 point | Status |
|---|---|
| "My job is now boring" or "safe?" replaces the job | Closed (line 440, table line 488). |
| Mixed job forms, live keeps the first | Closed, because the consolidation-only "is now" job form is gone. |
| "My name is Tom?!" sets the name | Closed (line 443, table row). |
| A repeated question suppresses the second search | Closed: it now triggers on "no turn of TARS in this session" and searches only TARS's turns. The new row agrees with the code's stop words. |
| Candidate limit, meaning of "no hit", summary coverage, "nothing recalled" wording | All answered in line 465 and the table. |

**Blocking**

**[P2] Line 440: the kept "I am now a …" form still replaces the true job from ordinary sentences.**
- **Reason:** the form takes any short noun that the job word lists don't reject, and job holds a single value. Saying it "stays as it is" keeps this, and nothing records it as an accepted risk.
- **Case:** I ran the current `parse_job_change`, which the plan keeps.

  | Sentence | Job stored |
  |---|---|
  | "I am now a vegetarian." | vegetarian |
  | "I am now a grandfather." | grandfather |
  | "I am now a believer." | believer |

  With "welder" stored, any of these replaces it, live and in consolidation.
- **Proposed text:** "The job form 'I am now a …' goes from automatic extraction, live and in consolidation; 'I now work as …' and 'remember that I am now a …' stay."
- **Table row:** job welder stored | "I am now a vegetarian" / "I am now a grandfather" | live and consolidation | welder stays.
- This only makes the rules refuse more and adds no sentence form. If you would rather keep the form, a written line accepting this case also closes the point.

**Non-blocking**

- **[P3] Line 465, "the summary line as shown holds its entry":** an entry cut short at the end of the line could count as held or not. Proposed: "holds its entry, whole or shortened".
- **[P3] Lines 441–443, question rule:** it names "my name is" and the job forms, but not "call me X" or "I am X". "Call me Tom?" can therefore still create a name when none is stored, though it cannot replace one. Proposed: "for every name form".

**What I checked**
- The diff `9c627e3..73f07a0`, the full 3A text and table, both round 4 reports and the section 6 answer.
- The relevant parts of `memory_rules.py`, `consolidate.py`, `recall.py`, `core.py` (memory phase and summary refresh) and the full-text search in `memory.py`.
- One read-only run of `parse_job_change` with Python 3.14.

I did not run the test suite, build the new forms or contact the robot. I changed nothing in the checkout.

SIGN-OFF: REJECTED — one P2: the kept "I am now a …" job form still replaces a true job from ordinary sentences such as "I am now a vegetarian".
