# M5-G5 C2b plan review R3 (Sonnet)

I found no P0, P1 or P2, so I approve draft 3 of §1B at `88bf686`. There are three P3s, none of them blocking. Line numbers refer to `docs/plans/2026-12-25-m5-g5-conversation.md`.

**Round-2 findings**
- **"Set a reminder for tomorrow at TIME":** closed (L344, L346, row 394).
- **"Call Bob for tomorrow at 9:00":** closed. L344 and L348 say it replaces the old §1.6 row.
- **Invalid time after "remind me about":** closed (L347, rows 392–393).
- **Advice that could name the wrong reminder:** closed (L328, row 377).
- **Day missing from the bulk question:** closed (L328, row 376).
- **Conflicting words for the model:** closed (L352). "Cannot forget facts" is kept, and existing sentences may be shortened.
- **The P3s** (day word inside a task, what counts as a time phrase, just after midnight, recording, changed C1 rows): all addressed.

**[P3] L325 and L327: time phrase with number words, and "at 8" after the optional "at"**
- **Reason:** "a number" does not say whether "eight" counts. L325 also removes an optional "at" before it looks for "at and a number".
- **Case:** with "cancel the eight o'clock reminder" or "cancel the reminder at 8", one builder could treat the number as a content word and answer "I have no such reminder." L327 shows that "at 8" is meant as a time, and nothing gets cancelled either way.
- **Proposed text:** "Numbers are digits or words. The time phrase is looked for before the leading 'at' is dropped."

**[P3] L347: "explicit time clause" is not defined**
- **Case:** "Remind me about the meeting tomorrow" could get the fixed reply or go to the model. Nothing is stored either way.
- **Proposed text:** "A time clause is a time phrase as in 1B.2, with or without a day word; a day word alone is none." If you want the fixed reply for a bare day word, say that instead.

**[P3] L325: "for tomorrow" after a task is always read as part of the task**
- **Case:** R2 is "call Bob", due tomorrow. "Cancel the reminder to call Bob for tomorrow" searches for the word "tomorrow" in the text and answers "I have no such reminder." That is safe, since nothing is cancelled.
- **Proposed text:** none needed. If you want it handled: "if no reminder fits with the day word as content, try it as the date."

**What I checked**
- The diff `c2476f1..88bf686` and both round-2 reports.
- The new text against its outcome table, §§1.2, 1.3, 1.5 and 1.6, and the start of §1A. Rows 373 and 376–378 agree with the rules.
- I found no way to cancel without a yes, to cancel a reminder other than the one named, or to store a wrong time.
- This was read-only. I ran no tests and did not re-read the C2a code this round.

SIGN-OFF: APPROVED — every round-2 P2 is closed in the text, and what remains are P3 wording points that cannot lose a reminder or store a wrong time.
