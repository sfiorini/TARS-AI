# M5-G5 C2b code review R5 (Sol)

[P2] A spaced hyphen lets a second time bypass the refusal in [memory_rules.py](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/src/tarsos/memory_rules.py:1016). At 3:00 PM, “Remind me around 8 PM - call Bob in 10 minutes” was refused on `7e91329`. On `1fab3df` it schedules a reminder for 3:10 PM, although §1B.3 requires refusal. `_BARE_LEAD_END` accepts en and em dashes but misses the spaced hyphen. Recognize the spaced hyphen as a boundary and add it to the generated two-time tests.

The round-four P2 examples and the time-first variant now get the fixed refusal. Across 39 ordinary set, read, cancel, and answer transcripts, the only changes were the two intended topic restorations. All 11 C2b test files passed. I found no cancellation without an accepted affirmative answer or mismatch between the stored time and the spoken confirmation.

SIGN-OFF: REJECTED — a spaced hyphen after a leading clock time bypasses the required two-time refusal.
