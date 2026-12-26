# M5-G5 C1 code review R3 (Sol)

[P2] A dash after a second count still sets the reminder early. “Remind me in 1 hour 30—to call Bob” stores `30—to call Bob` for one hour from now. The punctuation check misses both hyphens and em dashes. Recognize those separators and add a regression row that checks no reminder is stored. [memory_rules.py:841](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/memory_rules.py:841)

[P2] The time-first detector rejects whitespace the parser accepts. “In 10 minutes, remind me to stretch” with a nonbreaking space after the comma still parses as a ten-minute reminder, but core sends it to the model before trying to parse it. The parent commit handles it. Match the parser’s whitespace rules and cover the case through the core outcome table. [memory_rules.py:853](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/memory_rules.py:853)

[P2] The detector treats ordinary speech as a reminder attempt. “In training, seconds remind me that every moment counts” now gets the fixed reminder refusal. Tokenization drops the comma, then accepts `training` as a count because `seconds` is next. Require whitespace between a loose count and its unit, and preserve comma boundaries in the token scan. [memory_rules.py:890](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/memory_rules.py:890)

[P2] Escaped-line stripping introduces quadratic matching on runs of backslashes. An error string containing 8,000, 16,000, or 32,000 backslashes took 24, 99, and 389 ms locally. SSE error text reaches the helper before truncation. Match only at the start of each backslash run and add a long no-match case. [clock_line.py:35](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/clock_line.py:35)

[P3] The HTTP capture test verifies the exception message and classification text. Its metadata checks use fixed values without clock echoes and read `code` instead of `error_code`. Put echoes in both metadata fields and assert on the actual exception attributes. [test_m5g5c1_clock_line.py:474](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g5c1_clock_line.py:474)

All three focused test files passed at `022d7e8`. Against `3f604c0`, 25 selected cases failed, covering the reported comma, compound delay, task text, and escaped echo cases. A local journal fixture confirmed the new command selects the latest clock failure for the current invocation. The checkout stayed clean.

SIGN-OFF: REJECTED — A punctuated compound delay can still store an early reminder, time-first detection regresses valid and ordinary speech, and error stripping scales quadratically.
