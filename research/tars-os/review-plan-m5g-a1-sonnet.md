# M5-G amendment A1 review — Reviewer 1 (claudeAgent / claude-sonnet-5-6, medium)

Scope: `b9c0209..b4044bb`, plan only. Condensed by the orchestrator from the reviewer's final message. The
reviewer compiled scratch documents; no repo tests.

- **[P1] `one_arm` passes with no support under the arm** / 50/50 satisfies "50-80"; a scratch 50/50 full wave compiled
  (10.4 s) within every stated limit. / Require 80/80 before the arm leaves stowed. / High
- **[P1] Validator does not cover what the owner emits** / `time_scale` and `amplitude` apply later; at 1.2, height 80
  goes out near 86. / maintenance_owner.py:887-904, maintenance.py compile_sequence_phases / Validate after dials. / High
- **[P2] Several family rules cannot be tested as written** / arm range, speed, counting, tolerance. / High
- **[P2] Prefix rehearsal releases support while the arm is out** / recovery groups are legs, left arm, right arm. /
  maintenance.py compile_sequence_phases / Arms-first or refuse. / High on order, medium on consequence
- **[P3] Milestone table still says parallel** / High

No finding on automatic playback, <=12 s feasibility (80/80 plus full wave = 11.9 s) or D2.

SIGN-OFF: REJECTED — the written `one_arm` limits permit an unsupported isolated arm gesture, and the family validator does not cover the dial-adjusted trajectory the servo owner actually emits.
