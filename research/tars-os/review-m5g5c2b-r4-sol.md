# M5-G5 C2b code review R4 (Sol)

[P3] The new leading-time check can reject a task that starts with a clock time. “Remind me about 8 PM news in 10 minutes” saved the task “about 8 PM news” at 3:10 PM on `8df7c41`. On `7e91329` it gives the fixed refusal because the parser treats “about 8 PM” as a second scheduling time. Require a task boundary after the clock when “about” introduces a leading time, and add a regression test for the news phrasing. [memory_rules.py:1013](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/src/tarsos/memory_rules.py:1013)

The round-three P2 is closed. “One hundred twenty minutes” now gets the fixed refusal in the question form and in the two-time request. Compared 52 transcripts across set, read, cancel and answer paths. All 599 local C2b tests passed, including the simulated Stop-button case. The reviewed commit range contains no documentation changes. I found no cancellation without an accepted yes or mismatch between a stored due time and its spoken confirmation.

SIGN-OFF: APPROVED — The round-three P2 is closed and the only new finding is a non-blocking refusal.
