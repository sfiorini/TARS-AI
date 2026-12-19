# M6 P6 supervised hardware verification — findings (2026-12-19, INCOMPLETE / FAILED on motion)

Status: **P6 NOT PASSED — hardware motion exposed safety defects; `tars-servo` stopped +
disabled and de-energised; fixes and a repeat supervised session required before M6 closes.**
Owner present, confirmed "secured, go"; robot standing on its legs. Owner caught the robot during the bad motion **before it fell; no physical damage** (owner confirmed). Deployed code `3a803ee`
(M7 P7; includes M6 P4/P5).

## What passed
- **Enable + init:** `tars-servo` start clean (clean start after first fault; see below), health
  active MODE1 0x20, MODE2 0x04, PRESCALE 121; INA260 steady ~12.74 V / 0.04 A idle.
  `tars-doctor` **10/10 PASS** (pca9685 via owner health; servo_unit active/enabled).
- **Reset injection:** cleared PCA9685 MODE1 AI bit (`0x20 -> 0x00`) in one I2C write mid-run;
  watchdog detected and reinitialised within ~1.5 s: health back to MODE1 0x20/MODE2 0x04/
  PRESCALE 121, `tars-servo` still active, `NRestarts=0`.
- **Clean-stop hardware readback** (after faults/stop, lock free): PCA9685 MODE1 `0xB0`
  (RESTART+AI+SLEEP), MODE2 0x04, PRESCALE 121; **arms ch4–9 FULL_OFF** (ON=0, OFF_H=0x10),
  **legs ch0–3 hold** their last values — arms-first clean-stop sequence confirmed on hardware.
- **Throttle baseline:** `vcgencmd get_throttled = 0xe0000` (historical bits 16–19 only;
  current bits 0) before/after; temperature 60.9–62.6 °C; no Pi brownout/reboot.
- No source wiring/rewiring/purchases; owner restored the robot upright after the fall.

## What failed / defects found
1. **Shipped gesture clips move leg/height joints on a standing, unsupported robot and tip it.**
   Owner prompts: (1) "hello, how are you" → core gesture `shrug` (arms only) — "weird movement,
   then long time before it answered the wake word again"; (2) "thank you" → `nod`; (3) "goodbye"
   → `wave` — "movements are jerky and make the robot fall."
   Clips: `nod` mask = `left_height,right_height,left_leg,right_leg` (body lean used as a nod);
   `greet` mask = legs/height + right arm; `tilt`/`idle_look` also move height/legs.
   A biped standing open-loop (no IMU/balance control) becomes unstable/tips when height/leg targets move
   (observed tipping; owner caught it before it fell, no damage). `wave` arm clip (right_main −1→0.8, forearm −1→0.7, hand −1→1.0
   over 550 ms) also appeared jerky on hardware; provisional unmeasured `v_max`/`a_max` in
   `models/tars_servo.toml` were never calibrated (P6 was to measure them).
2. **Safety fault exit 4 did fire after the tipping incident, but the reason is not logged.**
   `tars-servo` exited status 4 at 08:51:11 (2 s after `wave` trigger at 08:51:09), health
   `status: stopped`; PCA9685 clean-stop verified. `ServoLoop._step` catches `ServoFault`
   (likely INA260 `OverCurrent > 1.5 A` from stalled/strained servos as the robot tipped (owner caught it); battery_mode=False rules out
   battery cutoff; throttle current bits 0) **without logging the reason or reading** —
   diagnosability defect. Clean stop after fault worked; unit did not auto-restart
   (`RestartPreventExitStatus=4`).
3. **Verification-artifact fault on first start:** external concurrent INA260 polling from a
   separate ssh script (reading 0x41 at 20 Hz) alongside `tars-servo`'s own 20 Hz INA260 reads
   produced a garbled reading (V dropped to 0.181 V / bad current) → ServoLoop safety fault →
   exit 4 clean-stop (arms FULL_OFF verified). Lesson: never poll INA260/PCA9685 concurrently
   with `tars-servo`; measurements must use the owner process or run while the unit is stopped.
   The earlier Imax 0.611 A / V dip 12.56 V during that first startup are **contaminated** by
   the same contention and are not valid measurements.
4. **No final clean-stop / smoothness / gesture end-to-end completion** because of the fall;
   `tars-servo` disabled+stopped at end; servos de-energised; robot safe.
5. **"Long time before wake word again" after prompt 1** not reproduced in logs: speaker
   verdicts at 08:48:23 match 0.988 and 08:49:45 match 0.996; no audio fault/restart seen.
   Could be owner pausing to watch the motion; unmeasured — revisit in retest.

## Required fixes before retrying P6
- Log `ServoFault` reason/reading (over-current/battery/non-finite) in `ServoLoop` + health
  reason; test. Consider logging applied gesture clip + refusal + fault cause.
- Make shipped co-speech clips safe for a standing unsupported robot: keep leg/height joints at
  reference (arms-only masks) for greet/wave/shrug/nod/tilt/idle_look, or add an explicit
  standing guard that refuses any clip changing leg/height targets unless the robot is secured/
  docked; redesign `nod` (no neck; use arm/body-free gesture) and soften arm amplitudes/speeds
  for provisional unmeasured limits. Re-run simulation/mixer tests + reviews.
- Decide safe hardware test posture for retry (e.g., robot sitting/on its back or supported in
  a stand with legs free but unable to tip; limit to one arms-only gesture at a time with owner
  ready to power off). Calibrate `v_max`/`a_max` from slow single-joint tests before multi-joint
  clips; measure real smoothness/commanded-tick plateau then.
- Record all disorders honestly; P6 evidence/review only after a clean supervised retry.

## Retest after arms-only fix (`db72092`, 2026-12-19 ~11:21–11:24 CST)
- `tars-servo` clean start, health active MODE1 0x20/MODE2 0x04/PRESCALE 121, doctor 10/10.
- Prompt 1: gesture `nod` applied (arms-only) — owner saw small arm movement; no fault.
- Prompt 2 (`greet`, arms-only right arm): `gesture applied: clip=greet` at 11:23:49.998;
  at 11:23:51.138 (1.14 s later) **`INA260 safety fault OverCurrent: over-current 1.505 A > 1.5 A
  (reading voltage=12.36125 V current=1.505 A)`**; `tars-servo` exited safety fault 4 and
  clean-stopped. Hardware readback: PCA MODE1 0xB0 sleep, MODE2 0x04, PRESCALE 121; arms ch4–9
  FULL_OFF (OFF_H 0x10), legs hold. `vcgencmd get_throttled` current bits 0 (no Pi brownout).
  Owner saw one arm move then servos off; a second prompt did nothing because unit was already
  stopped/disabled. No fall/no jerk; owner present.
- **Diagnosis:** arms-only redesign + standing guard work; fault reason logging works. The hard
  provisional `OVER_CURRENT_A = 1.5 A` threshold trips normal arm-raise current (peak 1.505 A
  with supply sag 12.75→12.36 V). Needs calibration: measure per-joint/clip current & speed
  limits on hardware, then set a documented over-current threshold (configurable?) with margin
  below stall/brownout risk, and re-check `v_max`/`a_max`/clip speeds. Supervisor remains
  stopped+disabled (safe, servos de-energised) until calibrated fix + review + retest.


## Supervised retest on fix #2 `97bf095` (2026-12-19 ~13:44–13:51 CST)
See `M6-P6-fix2-evidence.md` §Supervised retest. Summary: doctor 10/10; one arms-only gesture per
fresh `tars-servo` process: greet applied (peak 1.4125 A), wave applied (peak 1.325 A), nod
applied (peak 0.5675 A); no faults, no refusals, min voltage ≥11.93 V, throttle current bits 0;
clean stop readback MODE1 0xB0, MODE2 0x04, PRESCALE 121, arms ch4–9 FULL_OFF, legs hold;
`tars-servo` stopped + disabled, servos de-energised. Owner visual smoothness verdict pending.
