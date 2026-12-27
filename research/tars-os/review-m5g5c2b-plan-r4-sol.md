# M5-G5 C2b plan review R4 (Sol)

[P2] A single-match cancellation can still name the wrong day across midnight. [Plan line 328](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/docs/plans/2026-12-25-m5-g5-conversation.md:328) requires an absolute date for multiple matches but sends a single match through the ordinary time formatter. At 23:59 Saturday, “Cancel all my reminders for tomorrow” captures the only Sunday reminder. If the question plays just after midnight, the C2a formatter can still say “tomorrow at 8:00 AM” using the parse-time clock. A yes then cancels Sunday’s reminder while the question describes Monday. Proposed text “Resolve the day filter once at parse time. Every cancellation question with a day filter names the captured weekday and date, even when only one reminder matches.” Add a single-match case to the midnight test. Confidence verified against the plan and C2a formatter.

I checked `88bf686..bbc288c` against both round 3 reports, §§1.3–1.6 and 1A, the outcome table, and the approved C2a code. The AM/PM finding is closed, and the new bulk test covers multiple matches across midnight. The review was read-only. I ran no tests.

SIGN-OFF: REJECTED — A date-filtered cancellation with one match can still name the wrong day across midnight.
