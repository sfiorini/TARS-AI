# M5-G5 C3b plan review R3 (Sonnet)

**Review of plan §3B, round 3 (fixes only), at `fc0082d`: one P2.**

**[P2] Line 568 against lines 528 and 541: the second case in that row cannot happen as written**
- **Reason:** (c) looks at "the owner's last turn before this one". After "My name is Tefamo.", "yes", that turn is the "yes", because §1B.4 records an answer as a turn of its own. Line 528 makes the request turn the source of the name, so no fact has the "yes" as its source. By (c) the sentence is then no form and goes to the model. The row expects the reply for the name.
- **Concrete case:** "My name is Tefamo." → "yes" → "Forget that." One builder sends it to the model. Another, to turn the row green, skips answer turns and replies "I keep your name…". That skip would also change (c) after other questions.
- **Proposed text** (smallest, and nothing is changed by voice either way): split the row.
  - `no name stored: "My name is Tom.", then "Forget that."` → the reply for the name; nothing changed.
  - `"My name is Tefamo.", "yes", then "Forget that."` → model; the new name stays.
  - In (c), add: "An answer to a question is a turn like any other."

**[P3] Lines 532 and 575: no reply is named for a blocked like**
- **Case:** "Remember that my likes is tea" while the remembered dislike is active writes nothing. TARS must not then say it saved it.
- **Proposed text:** "The model gets the note that it was not saved, because the remembered dislike stands."

**[P3] Line 546: "the source turn" is singular**
- One yes can now end a fact and a note, or `dislike` and `dislikes`, with different source turns.
- **Proposed text:** "of the source turn of every ended fact and of TARS's answers to them."

**Round 2 status**

| Round 2 point | Status |
|---|---|
| Sonnet P2: "forget that" reaching the name | Closed in the rules (the name fits no form, and the source turn is defined); the table row above is left over |
| Sol: reading earlier turns changes facts before the answer | Answered by a written decision that is safe enough: it saves only what consolidation would have saved |
| Sol: row identity | Closed: the empty name slot is checked in the same transaction, and "same id, property and value is the same fact" is safe |
| Sol: selector precedence | Closed: exact sentences go first, "forget it" is no form, the name is excluded |
| Sol: remembered dislike | Closed: every equal like is blocked |
| Sol: history after a tap during the write | Closed: the history is cleared before the write, with rows 599 and 600 |
| Sonnet's P3s | Taken into the text |

**Checked**
- **Plan:** the diff from `4a3a03a` to `fc0082d`, §3B and its table, §3A.1 and §3A.2, §1B.4, and both round 2 reports.
- **Code:** the remember, statement and identity parsing, fact insert and supersede, and consolidation at `9725bdf`; turn persistence, summary refresh and conversation history at `edbd00b`.
- **Name and forgotten facts:** I found no path where a fact or the name changes or ends without the yes the plan requires, apart from the statements the plan says replace facts. I found no path where a forgotten fact comes back. Other mentions can still recite it, which the plan says openly.
- **Ordinary sentences:** the new text makes none of them start a question.

This was a read-only review: I ran no tests and changed nothing in the repository.

SIGN-OFF: REJECTED — one P2: the table expects the name reply for "Forget that" after a confirmed name change, but rule (c) with the stored "yes" turn sends it to the model.
