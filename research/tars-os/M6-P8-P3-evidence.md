# M6 P8 P3 — Disarmed maintenance runtime, exclusive sequence runner, live calibration CLI, monitoring/evidence (CLOSED 2/2)

Plan: `plan-m6-p8-movements.md` §6 (locked after Astra R4 APPROVED).
Commits in `~/Projects/TARS-OS` `main` (pushed at closure):
- `6d7ab1b` feat: add disarmed servo maintenance runtime
- `354d8a3` perf(calibration): avoid repeated movement catalog scans (O(N²) `show()` fix for Pi timeout=30)
- `1ec17d3` fix: close P3 R1 maintenance safety findings (Astra)
- `5b27d3f` fix: close remaining P3 R1 maintenance findings (iceman)
- `11f500f` fix(m6-p8-p3): close R2 maintenance safety races
- `c41246d` fix(servo): fence maintenance output at lease expiry
- `5a36dde` fix(servo): skip active health publish after mid-frame disarm

Record doc: `docs/plans/2026-12-19-m6-p8-p3-runtime.md`.
No hardware/I2C/service/deploy/live motion performed; `tars-servo` remains inactive/disabled and servos de-energised.

## Delivered (25 files, +8,144/−268)
- **Disarmed startup, arming & bounded lease** (`servo_main.py`, `servo.py`, `maintenance.py`, `maintenance_owner.py`, `deploy/systemd/tars-servo.service`, `doctor.py`):
  - `tars-servo` starts disarmed with no PWM/energization and publishes `disarmed` health.
  - One-use exact-operation arming tokens + bounded renewable leases; selective energization of required joints only.
  - Staged arming rechecks monotonic lease expiry after writer lock, before each energizing stage, and before active control.
  - Active maintenance frames recheck monotonic live lease expiry immediately before PWM write (post-sensor/limiter) and skip observer/active-health refresh once disarmed.
  - Restart/crash/watchdog/expiry cannot re-energize; atomic slot admission prevents concurrent arm+probe occupancy; direct disarm routes active probes through cancellation/verified disarm.
  - Abort fence cancels pending arm/probe before first energizing burst.
- **Exclusive sequence runtime** (`maintenance.py`, `maintenance_owner.py`, `servo.py`):
  - Dedicated servo-owned sequence runner (separate from `LayerMixer`); suppresses layers/freezes effective settings.
  - Authored move/hold timing, tick/commanded-settling phase barriers + dwells, bounded lateness/no skipped phases.
  - Distinct endings: verified normal recovery, operator graceful per-phase abort (incl. prefix rehearsal `confirm_supported` + validated recovery), emergency clean-stop (verified `FULL_OFF`/readback; strict PCA burst with no reinit/per-channel fallback).
  - Phantom emitted ticks eliminated (candidate `_q/_v` committed only after confirmed strict burst).
  - Terminal owner fault latch blocks rearm within same session; `disarm_pending` expiry preserves real `verified servo disarm failed` diagnosis.
  - `review_pending` quiescence (one-shot completion/readback; non-faulting safe disarm on review-pending lease expiry preserving reviewable samples/evidence).
  - Completion (`TEST_PLAY`/probe) published only after verified disarm/readback.
- **Approval & calibration revalidation** (`maintenance_owner.py`, `calibration_store.py`, `movement_store.py`, `motion_cli.py`):
  - `TEST_PLAY` and qualification predecessor freshness revalidated under writer lock through acceptance/token consumption.
  - Calibration store `show/probe/set/stage/activate/rollback` with mapping vs travel allowlist, 1-tick probe cap/bounds/return/disarm, machine-local staged TOML, exclusive-lock CAS activate/rollback, activation generation/revocation (rollback cannot resurrect prior approvals).
  - O(N²) catalog recompilation removed from `CalibrationStore.show()` (`354d8a3`).
- **Continuous monitoring & evidence recorder** (`servo.py`, `servo_health.py`, `maintenance_owner.py`, `maintenance_control.py`):
  - Continuous fresh INA260 monitoring from startup through settling (≤200 ms gaps on BOTH success and delayed error paths at every startup stage; terminal error/unwire/battery-mode verification fail closed).
  - Per-request/phase measurement windows (`first_at` preserved across multi-phase windows) in additive owner health; async bounded health publisher (`AsyncServoHealthPublisher`) prevents sink stalls on the 50 Hz loop and keeps armed owner health fresh.
  - Live P2-schema rehearsal/qualification evidence recording; authenticated local maintenance control socket; disarmed bus draining prevents normal core traffic from blocking maintenance.
  - Docs updated (`docs/deployment.md`, `docs/limitations.md`).

## Reviews
- **R1** (`354d8a3`): Astra REJECTED (6 P0 + 7 P1), iceman fallback REJECTED (3 P1 + 2 P2; subq unavailable, qwen4 quota exhausted) — `review-m6p8-p3-r1-{astra,iceman}.md`.
- **R2** (`5b27d3f`): Astra REJECTED (2 P0 + 3 P1), iceman REJECTED (1 P2 `first_at`) — `review-m6p8-p3-r2-{astra,iceman}.md`.
- **R3** (`11f500f`): Astra REJECTED (2 P0 post-check expiry + delayed error gap), iceman REJECTED (1 P3 `disarm_pending` expiry masks disarm failure) — `review-m6p8-p3-r3-{astra,iceman}.md`.
- **R4** (`c41246d`): Astra REJECTED (1 P2 mid-frame review expiry republishes false `active` health), iceman **APPROVED** — `review-m6p8-p3-r4-{astra,iceman}.md`.
- **R5** (`5a36dde`): Astra **APPROVED**, iceman **APPROVED** — `review-m6p8-p3-r5-{astra,iceman}.md`.

## Verification (orchestrator-reproduced final `5a36dde`)
- Laptop focused (`tests/test_servo.py tests/test_maintenance_owner.py`): **143 passed** in 10.88 s; R4 P2 regression test confirmed failing before fix.
- Laptop full (`--timeout=30`): **3,347 passed, 7 skipped**, 1 warning in 168.07 s; strict `mypy` **49 files** clean; `ruff` clean.
- Pi scratch (`~/tars-os-test`, `--timeout=30`): **3,342 passed, 12 skipped**, 1 warning in 242.45 s; strict `mypy` **49 files** clean; `ruff` clean.
- No hardware/I2C/service/deploy/live calls; `tars-servo` inactive/disabled, servos de-energised.

## Next
M6 P8 P4 — voice-by-name execution, reducer transitions, deterministic grammar (all 33 prebuilt canonical names/IDs + aliases/verbs/rejections), gates, ack ordering, busy/abort/recovery handling, simulated e2e across all 33 hardware-selected branches.
