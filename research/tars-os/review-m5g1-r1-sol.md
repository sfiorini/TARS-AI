# M5-G1 implementation review R1 — Reviewer 2 (codex / gpt-6.2-sol, medium)

Scope: `b9c0209..4df49a9`, full and cold. Condensed by the orchestrator from the reviewer's final message. 321 tests run,
passing; mutations in a disposable copy.

- **[P1] A failed PATCH can become active after restart** / persona.py:521 / directory fsync fails after `os.replace`: HTTP
  503 and live revision 0, but a fresh load gives revision 1 with the new value. / Verified
- **[P1] A cancelled voice turn can write after its replacement starts** / core.py:3172 / turn identity and `World.state`
  are read separately; tap plus a new THINKING turn between the reads lets the old command save. / Verified
- **[P2] Voice can announce a setting that PATCH already superseded** / core.py:3229 / Verified
- **[P2] The raw registry writer accepts reserved phrases** / movement_store.py:1140 / Verified
- **[P2] Incomplete and out-of-range commands fall through** / persona.py:289 / "-1", "one hundred and one", "humor setting
  percent", "one-hundred"; tell the model it cannot change settings. / Verified for parser and prompt
- **[P2] The composed prompt leaves precedence implicit** / persona.py:224 / Verified for the text
- **[P2] A FIFO blocks startup; quarantine copies are unbounded** / persona.py:395 / Verified
- **[P2] Revision reuse after corruption; maximum revision gives HTTP 500** / persona.py:459 / Verified
- **[P2] Suite misses `end_turn`, memory exclusion and directory fsync** / test_persona_core.py:186 / mutations survive. / Verified
- **[P3] Startup corruption bypasses the structured log** / core.py:3884 / Verified

SIGN-OFF: REJECTED — A post-replacement fsync failure leaves persisted and published settings inconsistent, and a cancelled voice turn can still start a write.
