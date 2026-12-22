# M5-G amendment A2 re-review — Reviewer 2 (codex / gpt-6.2-sol, medium)

Scope: `b4044bb..cbca52c`, plan only. Condensed by the orchestrator. Read-only, simulated output.

- **[P1] Fixed-cadence replay can approve a trajectory that exceeds the live speed cap** / 900 ms lift peaked at 1.221/s
  at steady cadence but 1.831/s with one 60 ms gap. / servo.py:1013 / Enforce the bound under production
  timing; mixed-cadence test. / Verified
- **[P1] Arms-first ordering alone leaves prefix rehearsals outside the family rules** / group phases, no timed return.
  / maintenance.py:594, 661; test_maintenance_owner.py:1726 / Reverse-ordered one-joint stow; scope to
  `talk_*` unless other paths are validated. / Verified
- **[P2] A height-only 79% support passes the tolerance** / 79% and 80% round 1 count apart. / tars_servo.toml:57 /
  Require authored 80/80; tolerance on output only; test axes separately. / Verified

Remaining A1 findings resolved; no unsafe case found for restoring an identical binding. A representative one_arm
fits: 9.8 s compiled, deadlines 22.15 s.

SIGN-OFF: REJECTED — A2 needs to enforce the speed cap under live frame timing and define prefix recovery trajectories that obey the family rules.
