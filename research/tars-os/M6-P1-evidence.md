# M6 P1 — Motion format v2 + servo calibration + assisted v1 migration: evidence

**Closed:** approved 2/2 (luna R4 APPROVED after M6 P1 fix commits `f8ddccd..a001d21`; subq R3 APPROVED;
round 1 both REJECTED: luna 2 P1 + 4 P2 + P3, subq P1 + 3 P2 + 6 P3). Commits: `a016c35` (servo
calibration + `models/tars_servo.toml`), `3dd4d9b` (motion v2 schema/easing/limiter `src/tarsos/motion.py`),
`439450c` (v1 migration), `13a533f` (docs), `cc876b6` (migration → local owner tool), `fc1f35d`
(fork clips removed, 6 original MIT motions shipped), `f8ddccd` (D5 docs), R1 fixes `749024d..c049628`
(10), `734ed2a` (linear ease removed + P3 nits), `a001d21` (wording). Docs/tests only — no deploy,
no hardware. Suites at close: 1810 passed / 6 skipped laptop, 1813 passed / 3 skipped Pi (incl.
voice raw commit), mypy strict 29 files, ruff clean.

## Key decisions/outcomes
- **D5 licence ruling:** fork `movements_defaults.json` is CC-BY-NC 4.0 → **not vendored** in the MIT
  repo. 33 migrated fork clips + clearance report removed from `models/motions/` (report archived in
  `motion-fork-migration-report.md`); repo ships **6 original clean-room MIT clips** (`wave`, `shrug`,
  `nod`, `greet`, `tilt`, `idle_look`); `scripts/migrate_movements_v1.py` is a local owner tool
  (`--in/--out`, default gitignored `models/motions-local/` or `$TARS_MOTIONS_DIR`, refuses tracked
  `models/motions/` case-insensitively including `--report` targets unless `--force`; `--variant
  auto|steps|steps_arms` defaults arms-installed when non-null; `--verify` fails on empty dir; no
  fork clip values/names in tests — synthetic `synthetic_demo_a/b` + fork-id guard).
- **Format v2** per design §8.1: poses/emotions/clips/segments/requires/mask/blend/ease/clock/repeat;
  validation; min-jerk, cubic ease-in-out, critically-damped spring; time-scaling; limiter.
  **`linear` removed as a clip ease** (inherent boundary velocity discontinuity cannot be
  acceleration-limited; idle_look → cubic_in_out).
- **`models/tars_servo.toml`:** channel map 0–3 legs / 4–9 arms (fork docs; cross-checked against
  `[SERVO]` values), pulse calibration/invert/offset as D2 facts, reference `arms_ready`, v_max/a_max
  marked **provisional/unmeasured software caps** (M6 P6 measures); duplicated `arms_ready` validated
  against ServoConfig at load; `pwm_resolution` must be exactly 4096.
- **Remote history caveat:** `origin/main` HEAD was fixed (f8ddccd fast-forward, only 6 original
  motions); the old `439450c` fork clips remain in git history only — **history scrub needs owner
  approval (force-push) before the M11 public flip**.
- **R1 fix highlights:** migration `--report` guard, case-insensitive tracked-dir check, repo-root
  default out; `steps_arms` migration + report disclosure; linear acceleration bound then removal;
  pwm_resolution 4096; plan corrected to D5; v_max/a_max markers; arms_ready consistency; ms bounds
  (sub-0.5 ms merged; oversized clip/step error); coverage tests. Full review ledgers in archive
  (luna/subq R1–R4).
