# M5-G1 implementation review R2 — Reviewer 2 (codex / gpt-6.2-sol, medium)

Scope: `4df49a9..ab6bd96`, fixes only. Condensed by the orchestrator. 186 persona and 341 related tests pass; fault injection and
mutations in a disposable copy. Both P1s fixed; the listed mutations now fail tests. All findings below verified.

- **[P2] A query or no-op set can announce a superseded value** / core.py:3302 / rendered before the TTS executor dispatch
- **[P2] A no-op PATCH reports an unconfirmed write as durable** / core.py:3203
- **[P2] The widened set grammar misclassifies input and can raise** / persona.py:319 / "75,please", "seventy five point five
  percent", and `²` raises ValueError
- **[P2] A quarantine retry can replace the original before confirming its backup** / persona.py:574
- **[P2] Corruption recovery can still reuse a revision** / persona.py:431 / two recoveries in one second
- **[P2] Raw registry writes treat spelling-only edits as new phrases** / movement_store.py:466

SIGN-OFF: APPROVED

Disposition (orchestrator): all fixed in round 2 except the query race of a few milliseconds before dispatch, accepted.
