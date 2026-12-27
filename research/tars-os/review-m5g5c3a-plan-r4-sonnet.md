# M5-G5 C3a plan review R4 (Sonnet)

Review of `1281f8c..9c627e3`, section 3A: one blocking finding, on criterion (c).

**Round 3 closure**

| Round 3 point | Status |
|---|---|
| "My name is Tom?" overwrites the name | Closed (line 441 and its table row). |
| First job sentence wins over the last | Closed for the two forms the row names. |
| Running-session row cannot retrieve TARS's turn | Closed: the second query now covers session turns. |
| "car" does not match "cars" | Closed by the written rule. |
| P3s: capitalised non-place, three-word limit, filler words, "no hit" counting, old-form summary | All answered in the text. |

**Blocking**

**[P2] Line 440 (table line 488): "My job is now X" still lets ordinary sentences and questions replace the job.**
- **Reason:** the form takes any phrase that passes the job word list, and it strips a trailing "?" before that check.
- **Case:** I ran today's `declarative_fact`, which this form keeps.

  | Sentence | Stored job |
  |---|---|
  | "My job is now boring" | boring |
  | "My job is now at risk." | at risk |
  | "My job is now easier" | easier |
  | "My job is now safe?" | safe |

- **Why it matters:** each would replace "welder", a single-valued core fact. The row "I think my job is now boring → no fact" only passes because of the "I think".
- **Two builds:** the text also does not say whether the "?" rule at line 442 covers this form, which sits in another bullet.
- Earlier rounds did not raise this.
- **Proposed text:** "The general form 'my/our … is now …' goes from consolidation, the job and occupation case included; 'remember that my job is now X' stays." In the table: "My job is now welder" / "My job is now boring" / "My job is now safe?" give no fact.

**Non-blocking**

- **[P3] Line 465, candidate limit:** say the limit counts only hits of the kind asked for, filtered before the limit. Otherwise short turn rows can fill it and crowd out episodes on a large store. Proposed: "Each second query searches only its own kind; the limit applies after that filter."
- **[P3] Line 465, "no hit of the kind":** say that a turn of another session is not a hit for the running session, and whether a turn later dropped as already in history counts. Proposed: "counted after the session filter, before the history filter."
- **[P3] Line 465, summary coverage:** today's recall skips any raw turn covered by an included summary, even when the shown summary was cut before that entry. A turn found by the second query can then vanish in a long session. Proposed: "a covered turn is skipped only when the summary line as shown holds its entry."
- **[P3] Line 496, third case:** "the conversation itself holds the last exchanges" is true only if the turn is in history, and then the second case would not show it either. The actual reason is that no content word is left. Proposed: "nothing from search (no content word left)".

**What I checked**
- Both round 3 reports and the section 6 answer.
- The diff and the full 3A text with its table.
- The relevant parts of `consolidate.py`, `memory_rules.py`, `recall.py`, `core.py` (memory phase and summary refresh) and full-text search in `memory.py`.
- One read-only run of `declarative_fact` with the project's `.venv`.

I did not run the test suite, build the new forms or contact the robot. I changed nothing in the checkout.

SIGN-OFF: REJECTED — one P2: the kept "My job is now X" form still replaces the true job from ordinary sentences and questions; dropping it closes the point.
