# M5-G3 plan review R4 — Reviewer 1 (claudeAgent / claude-sonnet-5-6, medium)

Scope: G3 delta `478e87b..b3c7daf`. Recorded by the orchestrator from the reviewer's final message.
Read-only source check; no tests run. All round 3 findings (own P2; Sol P1, P2, P2): resolved.

- **[P3] Some cancelled arms call no callback** / §3 owner acceptance / `disarm()` drops a pending arm and the
  servo thread's cancelled branches return without a callback, so a worker waiting only on callbacks could
  hold the store lock indefinitely. / servo.py:936, 1124-1128, 1215-1240 / One completion signal on every
  exit. / high
- **[P3] "Cancel generation" alone misses a disarm during staging** / §3 First-write fence / only the signal
  changes at once. / servo.py:929-935, 1122, 1187-1190 / Check both, as `should_stop` does. / high

SIGN-OFF: APPROVED

Disposition: both adopted in R5 (the second is Sol's P1).
