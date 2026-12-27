# 1C plan R1 Sonnet

**Section 1C review, round 1 (commit `e54f7ab`).** I found three P2s and a few P3s. I found no way to end a fact without a yes to a question that names it. Line numbers are in `docs/plans/2026-12-25-m5-g5-conversation.md`.

## Findings

**[P2] Lines 429–430: a saved note can be left out of "something of the same kind".**
- **Reason:** "Remember that I like jasmine tea" parses to a `note` ("I like jasmine tea"), not a `likes` fact. 1C.3 looks at "facts of the same property" and only says that equal facts and notes count as one. It does not say whether a note with no matching fact counts.
- **Case:** only the note is saved, and the robot hears "Forget that I like judgment team". One implementer asks about the tea. Another says "I have no saved fact like that", which is the failure this step is meant to fix.
- **Proposed text:** "A note that a statement or remember form reads as that property counts as a fact of it, and is said as that reading ('you like jasmine tea'). A note that reads as nothing does not count."
- **Table row:** only the note "I like jasmine tea" saved; "Forget that I like judgment team", then "yes"; asked about jasmine tea; the note is ended.

**[P2] Lines 412 and 419: noon and midnight are not named in the "two times" check, so a reminder can be set at the wrong time.**
- **Reason:** the shared definition at line 412 covers clock times "with AM or PM". The 1B.3 check looks for "at" plus a clock phrase. "Wherever 'at TIME' stands" does not clearly add noon and midnight to either that check or the "about / of" check.
- **Case:** "Remind me at noon to call Bob in ten minutes". I ran it on `53afec9`: it sets a reminder in 10 minutes with the text "at noon to call Bob". An implementer who adds noon only to the setting and cancel parsers keeps that result.
- **Proposed text:** "'At noon' and 'at midnight' are clock phrases everywhere one is read: setting, cancelling, the two-times check and the about / of check."
- **Table rows:**
  - "Remind me at noon to call Bob in ten minutes": not parsed.
  - "Remind me about lunch at midnight tomorrow": the not-parsed reply, not the model.

**[P2] Line 423: the new reply tells the owner to say AM or PM when they already did.**
- **Reason:** one text now answers every not-parsed reminder.
- **Cases:**
  - "quarter past nine pm", "20 past 4 p.m." and "5 to 9 pm" (lines 12, 31 and 32 of the recording transcripts).
  - "next Friday at 8 AM" and "in a few minutes" (1B.5 rows).
- **Effect:** the owner repeats AM or PM and fails again.
- **Proposed text:** "I did not get the time, so no reminder is set. Say it like this: remind me tomorrow at 8 AM to check the oven, or: remind me in 10 minutes to check the oven."

**[P3] Line 417: the test rule is wrong as written.** "Eight o'clock PM" and "8 p m" cannot have the same result as "8:30 PM".
- **Proposed text:** "…has exactly the result of the same sentence with that time written as h:mm AM or PM."

**[P3] Line 421: the cancel rule without AM or PM names only "8.30" and "eight thirty".** It is unclear whether "8.15" or "eight forty five" count.
- **Proposed text:** "every minute form of the list above, without AM or PM."

**[P3] Line 426: "changing a setting" leaves out "And what are your settings?".** Reading reminders is included, so reading settings should be too.
- **Proposed text:** "a settings command (change or read)".

**[P3] Line 432: "the reply of §3B.3 as today" can mean two things for a value over 80 characters.** It could be "That note is too long…" or "I have no saved fact like that…". The table suggests the second.
- **Proposed text:** quote "I have no saved fact like that. The memory page shows what I saved."

**[P3] Line 463: the 80 transcripts have no expected results.**
- **Proposed text:** "each with its expected result written beside it (time and task, or not parsed)". This matters for lines such as "Cancelled the reminder at 8.30 p.m.", "1700 hours" and "at 1330".

**[P3] Line 419: one noon and midnight rule has no table row.** Add "Cancel the reminder for tomorrow at midnight", which should name the one at 00:00 of tomorrow's date.

## What I checked
- **Plan:** 1C against 1.4–1.6, 1B and 3B.
- **Code at `53afec9`:** the reminder grammar, cancel parser, openings, forget planning, core routing order, gate answer rules and settings answer and lead handling. I also ran a few parser probes.
- **Transcripts:** the 80 recordings' output.
- **Yes before loss:** the new forget question names the fact. It reuses the existing answers, vetoes and the check at the yes.
- **"And", "also", "then":** the plan keeps them out of answers and statements. The shared opening function also serves those, so the code must use a separate, command-only path; the table rows at lines 202–203 of 1C's table would catch a mistake there.

I ran no test suites and changed nothing.

SIGN-OFF: REJECTED — three P2s: note-only facts are undefined in the misheard-forget path, noon and midnight can miss the two-times check and set a wrong time, and the new not-parsed reply asks for AM or PM that was already said.
