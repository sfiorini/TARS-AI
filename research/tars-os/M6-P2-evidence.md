# M6 P2 — PCA9685 50 Hz atomic-burst servo loop + safety core + doctor MODE2 probe fix

Status: **2/2 APPROVED** (round 2 subq-savant APPROVED; round 3 iceman-contributor APPROVED after
throttle-test P3 fix); verified laptop 1872 passed / 7 skipped, Pi 1876 passed / 3 skipped, mypy strict
31 files clean, ruff clean; **deploy pending alongside voice-02** (code+sim only; no hardware motion;
no servo process yet — doctor PCA9685 FAIL after power-loss chip reset is expected until M6 P4
`tars-servo` initializes the chip).

## Implementation (commits)
- `9273019` `servo_hw.py`: register map MODE1=0x00, MODE2=0x01, PRESCALE=0xFE, channel regs 0x06+4n;
  41-byte burst from 0x06; init PRESCALE=121 / MODE1=0x20 (AI) / MODE2=0x04; per-burst gate
  `(mode1&0x70)==0x20 AND mode2==0x04`; SimPca9685Transport (incl. S2 AI-loss corruption, sleep-gated
  PRESCALE, inject_reset); SimIna260Transport; LinuxPca9685Transport `/dev/i2c-1`.
- `b632163` `servo.py`: Ina260Monitor, ThrottlePoller, PowerSequencer, ServoWatchdog, enforce_requires,
  clean_stop, ServoLoop 20 ms frames.
- `d9a7cfe` doctor: PCA9685 probe reads MODE1@0x00, MODE2@0x01, PRESCALE@0xFE, requires PRESCALE=121.
- `0ada985` docs, `79701ac` tests, `dfeeae6` SCHED_FIFO helper.

## R1 findings (both reviewers REJECTED) and fixes
- **P0 PWM encoding inverted:** `4756b47` phase-0 ON=0, OFF=tick (width==tick); tick 0 → FULL_OFF
  (OFF_H bit4); decoder width/FULL_OFF; µs e2e tests 1500/500/2500 → 307/102/512.
- **P0 Linux burst split tx:** `4756b47` single `os.write` 41-byte transaction `[0x06+40B]`; single-tx
  read/write tests; docs no longer claim I2C_RDWR.
- **P1 channel order / clean_stop / PowerSequencer:** `5f3cd71` bursts indexed by `cal.channel`
  (channels 0–9 validated), FULL_OFF arms first per-channel fault-tolerant + SLEEP preserving original
  exception, legs untouched; staged legs(+heights) → left arm → right arm with 50–100 ms gaps and
  immediate first full frame.
- **P2 init sleep-gated PRESCALE + full reset model:** `4756b47`.
- **P2 INA260 reader/signed/finite/20 Hz:** `5f3cd71` I2C reader (0x01 signed 1.25 mA/LSB, 0x02
  1.25 mV/LSB), NaN/inf → ServoFault, 20 Hz deadline accumulator.
- **P2 throttle off RT + react:** `5f3cd71` run_async worker + fault/abort frame on throttled;
  R2 fix `c075b1d` loop polls every frame and `check()` reads only last completed flag (async result
  acted on next frame); R3 test `3c79307/3673c70/ba05ab3` interval 0.05 > frame 0.02, fixed faults
  frame 5 (frame_count 4) vs pre-fix frame 7.
- **P2 watchdog dead branch:** MODE1 bad → full reinit; MODE2-only bad → MODE2 reassert.
- **P2 requires semantics:** `enforce_allowed_joints` (+ compat alias), ServoLoop `allowed_joints=`.
- **P2 catch-up burst storm:** overrun resync `next_t=now`, drop frames; R2 test fixed `c075b1d` to
  stall at frame-boundary sleep, asserts overrun log, exactly 3+5 bursts, 5 frames.
- **P3:** explicit clock + MonotonicClock, os.sched_param, fd/driver close on exit, gate-variance,
  FULL_ON decode → 0xFFF (`c075b1d`), STATE updated.

## Ledgers
review-m6p2-r1-iceman-contributor.md, review-m6p2-r1-subq.md, review-m6p2-r2-subq.md,
review-m6p2-r2-iceman-contributor.md, review-m6p2-r3-iceman-contributor.md.
