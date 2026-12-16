# M4 P1 — round 1, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `5e8b644`, `e7c426d`, `37107a4` vs `7651864`. **SIGN-OFF: APPROVED** — no P0/P1/P2.
Verified 1560/4 skipped, ruff/mypy clean; reds reproduced at parent; fetch-window residual closed.
P3 (inferred, deferred, no change): `run_consolidation` takes its own backlog snapshot at thread
start; a Tap in the yield before that snapshot could start a turn while the run proceeds (harm needs
the new turn to persist its user row before the snapshot — a far longer path; negligible). Record as
deferred residual in M4 evidence/STATE decision log.
