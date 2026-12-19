# M6 P6 fix #2 — over-current tolerance/config + peak telemetry (APPROVED 2/2, deployed)

Owner finding (2026-12-19 retest on `db72092`): `greet` right arm fired then INA260 OverCurrent
1.505 A > 1.5 A at 12.36125 V at 1.14 s → exit 4 clean-stop; no brownout, arms FULL_OFF.
Owner: "There should be some tolerance. Went over just a little."

## Commits (`~/Projects/TARS-OS`)
- `6955bed` — initial implementation: `TARS_SERVO_OVER_CURRENT_A` band 1.0–4.0 default 2.5 A;
  3 consecutive 20 Hz samples over threshold; hard ceiling ≥4.0 A immediate; owner health
  schema-1 additive `ina260: {peak_current_a, min_voltage_v}`; doctor accepts.
- `443da86` — R1 fixes: distinct 50 ms acquisition-interval soft debounce (no double counting
  from startup/back-to-back or catch-up replay); single read per frame with missed slots dropped;
  initial probe retained and evaluated through startup safety/telemetry; env band capped at 3.9 A
  (4.0 == hard ceiling rejected); one-gesture-per-run calibration guidance + spurious finite
  sample caveat; L41 wording corrected; unsupported "5 A supply rating" claim removed (supply
  rating/stall margin unverified); NaN/inf telemetry + hard-ceiling log tests.
- `97bf095` — R2 fixes: runtime reads timestamped with `clock.now()` after acquisition (delayed
  read + frame resync cannot count one transient 3×); phase-preserving 20 Hz average cadence
  (`_last_ina260 += periods*50ms`, alternating 60/40 ms, one read/frame, no replay); pinned
  hard-ceiling and battery cutoff on uncounted reads; pinned probe-once delivery.

## Review
- R1: `gpt-6.3-astra` REJECTED (P1 back-to-back reads defeat debounce; P2 discarded probe;
  P3 L41 wording). Fallback `subq-savant-1.4-free` APPROVED (6 P3: same catch-up debounce,
  threshold 4.0 disables sustained path, cumulative telemetry vs per-gesture calibration, L41,
  unsupported 5 A supply claim, missing NaN/hard-ceiling tests).
- R2 delta: Astra REJECTED (P1 delayed runtime read used scheduled frame timestamp; reproduced
  actual read times [0,119,119,179] ms → false trip); subq APPROVED (3 P3: ~17 Hz which was
  cadence, uncounted-read cutoff pins, probe-once pin).
- R3 delta: **both APPROVED** (Astra; subq-savant independently re-killed 5 mutations).
  Ledgers: `review-m6p6fix2-r1-{astra,subq}.md`, `-r2-*.md`, `-r3-*.md`. qwen4-max quota
  exhausted (until 01-12 16:00 UTC); subq-savant fallback used.

## Verification (orchestrator-reproduced)
- Final `97bf095`: laptop full **3,102 passed / 7 skipped**; mypy 42 clean; ruff clean.
  Pi full rerun **3,096 passed / 12 skipped + 1 failed** on pre-existing unrelated
  `tests/test_tts.py::test_pwplay_writer_failure_latched_reraised_cleared_on_open_abort`
  timing flake (same file failed isolation; untouched by servo diff; implementer/full prior run
  at `443da86` green 3,093/12). Implementer at `97bf095`: focused 255/255 laptop+Pi, Pi full
  3,097/12, 4/4 mutations killed; earlier 6/6 killed at `443da86`.
- Package tests: over-current env band/default/reject 4.0; 3 distinct 50 ms faults; startup
  back-to-back single transient not fault; late-frame 160 ms single transient not fault;
  delayed-reader through `ServoLoop.run()` not fault before 3 distinct intervals and faults at
  3rd; hard-ceiling and battery cutoff on uncounted (<50 ms) reads; probe hard ceiling faults
  before energization; probe contributes telemetry and is delivered once; NaN/inf telemetry;
  hard-ceiling fault log fields; 20 Hz cadence (8 samples/s).

## Deploy
- Deployed 2026-12-19 code-only via rsync with all model/user-dir excludes to `~/TARS-OS`
  (`servo.py`/`servo_main.py` verified on robot: `OVER_CURRENT_MAX_A = 3.9`,
  `_last_ina260_sample_at`, `read_after_probe`).
- `tars-servo`: **inactive/disabled**; servos de-energised. `tars-core`, `tars-tts`,
  `tars-audio` remain active and were not restarted. Model dirs preserved (`models/voices/mike`,
  whisper/campplus/arctic/motions; `models/motions-user` absent on robot).

## Pending
- Separate owner-present preflight/go for supervised P6 retest with robot secured/supported:
  fresh `tars-servo` process per arms-only gesture (one gesture per run); read owner-health
  `ina260.peak_current_a`/`min_voltage_v`; measure emitted ticks/INA260 without concurrent I2C
  polling; then calibrate threshold/speed/amplitude from measured operating/stall margins.
- Supply rating and stall/load margins remain unverified; threshold 2.5 A and ceiling 4.0 A are
  provisional. No claim of physical smoothness/clearance is made.

## Supervised retest on `97bf095` (2026-12-19, owner present, robot secured/supported)
Preflight: `tars-servo` enabled+started clean (NRestarts=0), doctor **10/10 PASS** (pca via
owner health, no external I2C), throttle `0xe0000` (current bits 0), health active
MODE1 0x20/MODE2 0x04/PRESCALE 121. Each gesture ran in a **fresh servo process**, one
arms-only co-speech gesture per run; owner voice prompts; no external I2C polling during runs.

| gesture (process) | startup health peak / minV | applied clip | post-gesture health peak / minV | faults |
|---|---|---|---|---|
| greet (pid 707115) | 1.0825 A / 11.9325 V | `greet` source=cospeech 19:47:12.575 | **1.4125 A** / 11.9325 V | none |
| wave (pid 707892) | 0.45125 A / 12.57375 V | `wave` source=cospeech 19:48:46.890 | **1.325 A** / 12.38125 V | none |
| nod (pid 708322) | 0.1375 A / 12.65375 V | `nod` source=cospeech 19:50:00.733 | **0.5675 A** / 12.53125 V | none |

- All three clips applied (`gesture applied: clip=... source=cospeech`), `tars-servo` remained
  active after each (no INA260 fault, no exit 4); no `gesture refused`, no fault logs. Prior
  old-threshold trip case `greet` peaked **below** the old 1.5 A this run (1.4125 A) and far
  below the new 2.5 A threshold; `wave` peak 1.325 A; `nod` 0.5675 A. Min voltage stayed
  ≥11.93 V (largest gesture sag on wave ~12.57→12.38 V); no brownout, throttle current bits 0.
- Final clean stop (after nod, then `systemctl --user stop/disable`): health `stopped`,
  `active:false`; hardware readback **PCA9685 MODE1=0xB0 (RESTART+AI+SLEEP), MODE2=0x04,
  PRESCALE=121; arms ch4–9 FULL_OFF=True (ON=0, OFF=0, OFF_H=0x10); legs ch0–3 hold last
  values** (ch0/ch1 OFF=335, ch2/ch3 OFF=314); `tars-servo` **inactive/disabled**; servos
  de-energised.
- Health telemetry is session-cumulative and includes startup energization; per-gesture
  deltas above are inferred from startup→post comparisons (peak/min extremes). Threshold 2.5 A
  and ceiling 4.0 A remain provisional; owner visual smoothness/jerk assessment still to be
  recorded before P6 is declared passed.
- Calibration observations: startup peaks varied 0.14–1.08 A across fresh starts; arm gesture
  peaks 0.57–1.41 A; supply min ~11.93 V at startup (dip ~0.8 V from 12.74 V idle) and ~0.19 V
  during wave. Supply/buck rating and servo stall margin remain unverified.
