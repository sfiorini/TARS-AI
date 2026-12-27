# M5-G5 C2b plan review R4 (Sonnet)

I found no P0, P1 or P2 in draft 4, so I approve it. The two P3s below don't block.

**Round 3 findings**
- **Sol P2, full clock phrase in a selector:** closed. Line 325 takes the longest phrase and never leaves AM or PM as a content word, and the new 8:30 PM table row tests it.
- **Sol P2, date across midnight:** closed for the bulk question. Line 328 names the captured date, and the table row covers midnight.
- **Sonnet's three P3s:** the number-words and "at 8" points are closed on line 325. The "time clause" point is mostly closed (see the first P3). The "for tomorrow" after a task case needed no change and cancels nothing.

**[P3] Line 347: "a time phrase that is not a valid time" leaves two cases open**
- **Reason:** a 1B.2 time phrase covers clock times only. The same line then says "without a time clause".
- **Cases:**
  - "Remind me about the oven in a few minutes" (or "in 2.4 hours") has no time phrase, so it goes to the model.
  - "Remind me about the meeting on Friday at 3 PM" has a valid time phrase but still does not parse. By the letter, it fits neither branch.
  - One builder could give either sentence the fixed reply and another could send it to the model. Nothing is stored either way.
- **Proposed text:** "'Remind me about / of …' that holds a time phrase (as in 1B.2) or an 'in …' delay, and is not parsed, gets the fixed reply; with neither (a day word alone is neither), the question fallback of §1.3 stays."

**[P3] Line 328: the single-reminder form and "tomorrow"**
- **Reason:** "never 'today' or 'tomorrow'" is followed by "(one: the form for one, which names its time)". The usual time wording can say "tomorrow".
- **Case:** "Cancel all my reminders for tomorrow" at 23:59 with one match could ask "…tomorrow at 8:00 AM: call Bob?" just after midnight. The reminder is fixed by id, text and time, so only the wording is affected.
- **Proposed text:** "(one: the form for one, with weekday and date when a day was said)".

**What I checked**
- The diff `88bf686..bbc288c` and both round-3 reports.
- Section 1B in full, including its table, against §§1.2, 1.3, 1.5, 1.6 and 1A.3–1A.5.
- The reminder time grammar and reply wording in `memory_rules.py` in the C2a checkout (`23dfcd6`).
- The new table rows agree with the rules, and 27 December 2026 is a Sunday.
- I found no way to lose a reminder without a yes, cancel the wrong one or store a wrong time.
- This was read-only. I ran no tests.

SIGN-OFF: APPROVED — both round-3 P2s are closed, and the two remaining P3s cannot lose, wrongly cancel or mistime a reminder.
