# M5-G5 C2b code review R6 (Sol)

[P3] An en or em dash with a space only after it now lets a second time through. [memory_rules.py](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/src/tarsos/memory_rules.py:864)

At 3:00 PM, `1fab3df` refused “Remind me around 8 PM— call Bob in 10 minutes.” `edbd00b` stores it for 3:10 PM and reads that time back. `_TIME_SEP` recognizes a dash preceded by whitespace or immediately followed by a letter, leaving this spacing out. Use one shared separator rule that handles both one-sided spacings, and add both to the generated test matrix. The conflicting times and accurate readback make this nonblocking.

The round-five spaced-hyphen P2 is closed. All 11 C2b test files passed, and 48 ordinary set, read, cancel, and answer transcripts produced identical results on both commits. The cancellation tests required an accepted affirmative answer, and the set confirmations matched the stored times. Verification was local.

SIGN-OFF: APPROVED — the round-five blocker is closed, with one nonblocking dash-spacing regression.
