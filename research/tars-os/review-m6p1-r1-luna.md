# M6 P1 — round 1, codex/gpt-6-luna (reasoningEffort xhigh; fallback reviewer while Hydrogen quota out)

Scope `69cbbad..f8ddccd`. **SIGN-OFF: REJECTED** — 2 P1, 4 P2, 1 P3.
- **[P1] fork-matching fixture values:** test_migration.py:75 `bow` fixture uses same ordered height/leg
  pose values as fork movements_defaults.json first two steps (exact match verified; copied vs
  coincidental inferred). Replace with unrelated synthetic sequence.
- **[P1] `--report` bypasses D5 guard:** guard checks only out_dir; explicit --report written into
  tracked models/motions/ rc=0 without --force (reproduced). Apply same resolved-path refusal to
  report target / constrain report to out_dir.
- **[P2] linear easing not acceleration-limited:** `effective_duration` linear branch sets accel factor
  0; sample_linear velocity jumps 0→dq/duration in one frame (50 Hz dq=1 v=1 a=1 → T_eff=1s but accel
  50/s²). Shipped idle_look uses linear. Use accel-aware curve or propagate limiter completion times
  to marks/timing.
- **[P2] pwm_resolution validation accepts 8192** (PCA9685 is fixed 12-bit/4096; 1500 µs→614 ticks).
  Require 4096.
- **[P2] M6 plan still says commit 33 migrated fork clips** (P1 row line 54, exit criterion line 62) —
  conflicts D5 addendum/current shipped state. Update to local-only migration + no commit.
- **[P2] v_max/a_max in tars_servo.toml not labelled unmeasured/provisional.**
- **[P3] `--verify` passes an empty directory** ("verified 0 motion file(s)" rc 0) — fail when none found.
