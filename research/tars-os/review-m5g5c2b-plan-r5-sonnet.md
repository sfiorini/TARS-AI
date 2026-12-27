# M5-G5 C2b plan review R5 (Sonnet)

**Round 4 findings: all closed**
- **Sol P2, single match across midnight:** closed. Line 329 works the date out once, at parse, and never says "today" or "tomorrow" in a cancel question or its outcome. A day-filtered single match names weekday and date. Row 378 tests it, and 27 December 2026 is a Sunday.
- **Sonnet P3, single-match form and "tomorrow":** closed by the same line.
- **Sonnet P3, "Remind me about / of …" not parsed:** closed. Line 348 takes the proposed rule, so "in 2.4 hours" and "on Friday at 3 PM" now get the fixed reply.

No P0, P1 or P2 found. Two P3s, neither blocking:

**[P3] Line 348: 'an "in …" delay' is not bounded**
- **Reason:** line 343 defines the accepted delays, but not what counts as a delay that fails to parse.
- **Case:** "Remind me about the oven in a bit" could get the fixed reply from one builder and go to the model from another. Nothing is stored either way.
- **Proposed text:** 'or "in" followed by a number, "a", "an", "half" or "a few / a couple of" and a time unit'.

**[P3] Line 329: the "I have 2 like that: …" list is not covered**
- **Reason:** the new day rule covers "a cancel question and its outcome". The list is neither, so line 313's ordinary wording applies and may say "tomorrow".
- **Case:** "Cancel the reminder to call Bob" at 23:59, with two matches due the next day, can be heard just after midnight as "tomorrow at …". No question is held and nothing is cancelled.
- **Proposed text:** 'Days in a cancel question, its outcome and the "I have N like that" list'.

**What I checked**
- The diff `bbc288c..6152ddb` and both round 4 reports.
- Section 1B in full with its table, against §§1.3, 1.5 and 1A.4, and the first rows of §1.6.
- `reminder_reply` in the C2a checkout (`src/tarsos/memory_rules.py:1129`).
- The new wording agrees with line 328, the 00:00 to 03:59 rule on line 346, the recording example on line 354 and rows 366, 373, 377 and 378.
- The new text adds no way to lose a reminder without a yes, cancel the wrong one or store a wrong time.

This was read-only, and I ran no tests.

SIGN-OFF: APPROVED — the round 4 P2 and both P3s are closed, and the two remaining P3s cannot lose, wrongly cancel or mistime a reminder.
