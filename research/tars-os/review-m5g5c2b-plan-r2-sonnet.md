# M5-G5 C2b plan review R2 (Sonnet)

**C2b plan review, round 2 (`c2476f1`, §1B): no P0 or P1, one P2.** Line numbers refer to `docs/plans/2026-12-25-m5-g5-conversation.md`.

**[P2] L343–345: "for tomorrow" contradicts the new "set a reminder for TIME" form.**
- **Reason:** L343 says "tomorrow" directly after "for" is task text, and so is the time that follows it. L345 adds "for TIME + to task", where "for" introduces the schedule. TIME on L343 is a clock time without the day word, and "for TIME tomorrow" is not listed.
- **Case:** "Set a reminder for tomorrow at 8 AM to call Bob". One builder refuses it under the exception. Another treats "tomorrow at TIME" as the TIME of the set form and stores it for tomorrow 8:00 AM. "Set a reminder for 8 AM tomorrow to call Bob" splits the same way. This is a likely way to ask for the new feature, and no table row settles it.
- **Proposed text:** "In the set/create/add/make forms, the 'for' that directly follows 'reminder' introduces the schedule, not the task: 'for tomorrow at TIME to …' and 'for TIME tomorrow to …' mean tomorrow. The task-text exception applies to every other 'for'." Add both to the stored rows. If you would rather refuse them, say so and add them to the "not parsed" row.

**[P3] L350: the abilities text needs two things said.**
- "Forget facts by voice" is in the same sentence being replaced (L77). Say "keep: 'You cannot yet forget facts by voice.'", or a builder may drop it and the model may claim it forgot something. The L143 row should keep "Forget that."
- The budget is tight. The current full text is 914 of 1000 characters, and the new content will not fit unless the existing sentences are shortened. Say that they may be.

**[P3] L325: a day word belonging to the task gives a false "no such reminder".** "Remind me in an hour to pack for tomorrow" stores "pack for tomorrow", due today. "Cancel the reminder to pack for tomorrow" then filters on tomorrow's date and finds nothing. The reminder still fires. Proposed text: "A day word directly after for, about or of is a content word, not a date filter, except when it is the whole selector."

**[P3] L325: "time phrase" is not defined.** Say it is "at" plus a number, a number with AM or PM, "N o'clock" or h:mm. Otherwise "the reminder at the office" may be read as a bad time.

**[P3] L312 and L344: does the 00:00–03:59 wording also apply to read and cancel replies?** They share the reply function. Proposed text: "set confirmation only", or "every reply".

**[P3] L351: recording is stated for the question and its answer only.** Say whether a read reply and "You have no reminders." / "I have no such reminder." are recorded too.

**[P3] L140 and L146: two C1 rows are now superseded.** The "hour and a half" sentence is now stored, and "call Bob for tomorrow at 9:00" is now refused. Note this, as L350 does for the abilities row, so their tests are changed on purpose.

**Round 1:** every P2 from both reviews is closed in the text or answered by a decision.
- **Unconfirmed "yes":** safe enough. "Okay", "right" and "sure" are excluded, and a cancelled row stays visible with its status on the memory page, which I checked in the code. A television "yes" remains a stated, accepted risk.
- **Identical row under a reused id:** safe enough.
- **"Remind me about the oven tomorrow at 8":** this now goes to the model, which is acceptable under the brief.

**What I checked:**
- §1B against §1.3–1.6 and §1A.
- C2a's answer forms, gate rule (c), question timing in the reducer, core turn order, stop words, reminder parser, openings, store methods, memory page and abilities text.

I found no path that cancels without a yes, cancels a different reminder from the one confirmed, or stores a wrong time. This was a read-only review; I ran no tests.

SIGN-OFF: REJECTED — one P2: "set a reminder for tomorrow at TIME" can be built as either refused or stored, because the "for" exception collides with the new "for TIME" form.
