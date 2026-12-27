# M5-G4 Stop page code review R3 (Sol)

[P2] The clock can abort Stop before the five-second deadline. Taking the larger delta at every sample accumulates rounding differences between the two clocks. In the page harness, two clocks rounded to 100 ms with a 50 ms offset caused `4655f37` to abort at 4.25 s and discard a successful reply at 4.5 s. `b9c9664` displayed “Stopped.” for the same reply. Use monotonic elapsed time and apply a wall-clock correction only when the gap exceeds clock precision. Add a regression test with repeated timer ticks. [stop.js:63](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/static/shell/stop.js:63)

[P2] The deployment guide says interior whitespace triggers the bad-character message. In the page harness, **Use token** saved `tok 123` and showed “Ready.” **Stop** sent a token containing an ordinary space. The validator accepts printable ASCII spaces. Qualify the new sentence to cover interior whitespace outside printable ASCII and test that distinction. [deployment.md:1164](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/docs/deployment.md:1164)

All 81 Stop page tests passed. The page harness confirmed the backward-clock fix against the parent commit, rejected a late reply after simulated sleep, and accepted a normal 300 ms reply. The pointerless-click fallback was outside the fix scope under the recorded decision.

SIGN-OFF: REJECTED — The new clock can discard an on-time Stop reply, and the token guide contradicts the page’s handling of interior ASCII spaces.
