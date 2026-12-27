# M5-G5 C2b plan review R3 (Sol)

Reviewed `88bf686` against both round-two reports, §§1.3–1.6 and 1A, and the approved C2a code at `23dfcd6`. The two “set a reminder for tomorrow” forms, superseded C1 rows, invalid-time example, next-reminder advice, and model guidance are resolved. The review was read-only. I ran no tests.

[P2] [Plan line 325](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/docs/plans/2026-12-25-m5-g5-conversation.md:325) leaves `h:mm` with AM or PM open to partial matching. For “Cancel the reminder for 8:30 PM,” one implementation can use `8:30 PM` as the time. Another can take `h:mm` as the time and leave `PM` as a content word, selecting a morning reminder such as “send PM report.” Proposed text “Use the full §1.5 clock phrase, including AM or PM after hh:mm. Extract the longest complete time phrase. Never leave its AM or PM as a content word.”

[P2] [Plan line 345](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/docs/plans/2026-12-25-m5-g5-conversation.md:345) leaves the date reference open across midnight. If “Cancel all my reminders for tomorrow” is parsed Saturday at 23:59 and the question plays Sunday at 00:00, the captured rows are Sunday’s. Formatting from parse time, as C2a’s set reply does, can make the question say “tomorrow” while it is already Sunday. Proposed text “Resolve the selector once to a local calendar date. In a date-filtered cancellation question, name that captured date by weekday and date.” Add a midnight-crossing row.

SIGN-OFF: REJECTED — The cancellation grammar can select the wrong time, and a bulk confirmation can name the wrong day across midnight.
