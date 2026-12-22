# M5-G1 implementation review R1 — Reviewer 1 (claudeAgent / claude-sonnet-5-6, medium)

Scope: `b9c0209..4df49a9`, full and cold. Condensed by the orchestrator from the reviewer's final message. 386 tests run,
passing; mutations in a scratch copy.

- **[P1] A failed directory fsync reports "not changed", but the change is on disk** / persona.py:465-526 / also reuses
  revision N+1 and leaves `_keep_copy_before_write` set. / High
- **[P2] Near-miss and out-of-range commands reach an LLM that nothing tells it cannot change settings** /
  persona.py:196-210, 289-312 / High on parsing, medium on model output
- **[P2] The prompt never says fixed rules outrank the dials** / persona.py:196-260 / High
- **[P2] No test fails if voice drops its pre-write turn check** / core.py:3229 / removing the guard leaves 142 persona
  tests green; no concurrent PATCH versus relative voice test. / High
- **[P3] Registry refusal covers `associate` only** / movement_store.py:1112, 1181 / also movement names. / High
- **[P3] Store edges** / persona.py:397, 465-511 / FIFO blocks open; `.corrupt.N` copies pile up on failed saves.

SIGN-OFF: REJECTED — a directory fsync failure after the replace makes TARS say the setting has not changed when it is already on disk and becomes active after restart.
