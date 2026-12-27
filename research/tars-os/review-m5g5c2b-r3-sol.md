# M5-G5 C2b code review R3 (Sol)

[P2] The shared delay recognizer requires “and” after “hundred.” In the simulated voice path, “Remind me about the oven in one hundred twenty minutes” reached the model instead of giving the fixed refusal. “Remind me in one hundred twenty minutes to call Bob at 8 PM” stored an 8 PM reminder instead of refusing the two times. The reply correctly read back 8 PM. Accept both spoken forms in the shared recognizer and add an integration row for each path. [memory_rules.py:1001](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/src/tarsos/memory_rules.py:1001)

[P3] The Stop-button test checks speech and reminder state, so a regression that drops the stop request or omits the recorded confirmation could still pass. Assert that the mocked safety-stop function was called and that the “yes” and cancellation reply appear in the stored turns. The separate simulation verified that the Stop-button handler ran and both turns were recorded. [test_m5g5c2b_outcomes.py:320](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/tests/test_m5g5c2b_outcomes.py:320)

Compared 159 transcripts against `5209619`. Verified accented selectors, dotted meridiems, the named two-time refusals, and the tap and wake write guards. I found no cancellation without an accepted yes or mismatch between a stored time and its reply. At `8df7c41`, all nine C2b test files ran locally with 536 passed and 0 skipped. The checkout stayed clean.

SIGN-OFF: REJECTED — An ordinary spoken delay still reaches the model or allows a two-time request to be stored.
