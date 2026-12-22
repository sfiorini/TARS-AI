# M5-G amendment A1 review — Reviewer 2 (codex / gpt-6.2-sol, medium)

Scope: `b9c0209..b4044bb`, plan only. Condensed by the orchestrator from the reviewer's final message.

- **[P1] Support direction conflicts with the owner's description** / 50-80 commands height extension and backward swing per
  the calibration labels; owner says shoulder rise, leg forward. / movement_catalog.py:581, tars_servo.toml:33,
  DECISIONS.md:681 / State directions; owner confirmation under support before approval. / Verified
- **[P1] Family check leaves actual output and support order underspecified** / start transition and per-joint
  limiting come after clip compilation; "support fully in place" undefined. / maintenance_owner.py:893,
  maintenance.py:286, servo.py:1309 / Define support, order and counts; validate effective execution. / Verified
- **[P2] The rehearsal clock can still expire a granted approval** / movement_store.py:1663, 1970 / Say which
  timestamps govern issuance; keep integrity and binding checks. / Verified
- **[P2] A restored binding can revive a stale approval** / movement_store.py:1944, 2195 / Durable
  invalidation; test A -> B -> A. / Inferred

SIGN-OFF: REJECTED — A1 must resolve the support-direction conflict and define the family checks over the commands the servo owner actually emits.
