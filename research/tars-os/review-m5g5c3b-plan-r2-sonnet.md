# M5-G5 C3b plan review R2 (Sonnet)

**Review of section 3B at `4a3a03a`, round 2: one P2, the rest P3.**

**Round 1:** every P0 to P2 from both reports is closed or answered by a written decision that is safe enough. One Sonnet P3 is still open (the source turn of a name written by a yes) and is part of the P2 below.

**[P2] Lines 540-541 and 528: "forget that" can reach the name**
- **Reason:** (c) takes all active facts whose source is the owner's last turn, and the name is a fact. Line 541 says the name is kept and only changed. Line 528 also does not say which turn is the source of a name written by a yes: the request or the "yes".
- **Case 1:** no name is stored. "My name is Tom." then "Forget it." One builder asks to forget the name, and a yes ends it, so the next "my name is …" is written without a question. Another builder sends the sentence to the model.
- **Case 2:** after "Okay, Tefamo.", "Forget that." offers the name only if the source is the "yes" turn.
- **Proposed text:** "The name is never a fit of (a), (b) or (c); when (c) has nothing else left, it is no form. A name written by a yes has the request turn as its source." Add both cases to the table.

**[P3] Lines 538, 542, 583: "Say which one" can have no possible answer**
- "Remember that I don't like tea" plus a plain "I don't like tea" can leave both a `dislike` and a `dislikes` row. A note can also sit beside `likes`.
- No sentence selects just one of them. "`dislike` and `dislikes` are one" can also be read as one fit or two.
- **Text:** "Fits that say the same statement are one question, and yes ends them all." Change row 583 to match.

**[P3] Line 539: job and occupation**
- "Remember that my occupation is nurse", then "Forget my job", finds nothing if the two are not treated as one.
- **Text:** "job and occupation are one, as for duplicates."

**[P3] Lines 527 and 561: "as today" does not mean "nothing changed"**
- Today `extract_explicit` adds a new name row for an equal name, so "stefano" replaces "Stefano" and the row's id and start time change.
- **Text:** "An equal active name, letter case aside: nothing is written."

**[P3] Line 523: how an answer is read**
- Openings and quotation marks are not specified, so "Tars, yes" or "Okay, yes" may count for one builder and not another.
- **Text:** "Openings, quotation marks and other letters as in §1B.2."

**[P3] Lines 542-543: some replies are missing**
- There is no wording for `always`, `never` and `prefer` facts ("your always is …").
- For the name, "so I forgot nothing" is the wrong reply, and no write-failure reply is named.
- **Text:** "you always / never / prefer VALUE"; for the name, "That had changed, so I changed nothing."

**[P3] Line 544: rebuilding the summary**
- With the summary deleted, today's refresh reads from turn id 0, so it takes the oldest turns first. A long session would lag for several turns.
- **Text:** "It is built again from the newest turns, as for the old form."
- Also say that every turn of a 3B.3 form is stored without an index row, including the "Say which one" and "too long" replies, which contain values or end without a question.

**Possible cut:** drop "forget it" from (c). People say it to mean "never mind", and "forget that" covers the need.

**What I checked**
- **Plan:** 3B against §1B, §3A, its own table and both round 1 reports.
- **Code at `9725bdf`:** consolidation, the remember, identity and statement parsers, fact insert and supersede, the turn and summary store, summary refresh, and parts of recall.
- **Code at `edbd00b`:** the reminder answer flow and the conversation history.
- **Forgotten facts:** I found no path by which one comes back after a yes. It can be recited only through other mentions, which line 545 says openly.
- **The name:** no path changes it without a yes, apart from letter case (the P3 above).

This was a read-only review: I ran no tests and changed nothing in the repository.

SIGN-OFF: REJECTED — one P2: bare "forget that/it" can offer to end the name against line 541, and the source turn of a confirmed name is undefined, so two builders would build different behaviour.
