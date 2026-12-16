# M6 P2 — R1 iceman-contributor-free (pi, thinking high)

Scope `a8f872d..dfeeae6`. **SIGN-OFF: REJECTED** — 2 P0, 3 P1, 6 P2, 3 P3.
## P0
- **PWM pulse encoding inverted:** channel_from_ticks uses ON=tick OFF=(0x1000-tick)&0xFFF → width =
  4096−2*tick (~15–19 ms at 1500 µs tick 307 → 3482 counts = 16.99 ms; 500 µs → 18.9 ms; 2500 µs →
  15.0 ms). Correct phase-0 pulse: ON=0, OFF=tick; decode width OFF−ON. Docstring wrong. Test
  roundtrip only ON; tautological off-time test. Fix encoding + semantic width tests (1500 µs → 307
  count HIGH; 500/2500 → 102/512); handle tick=0/full-off explicitly.
- **LinuxPca9685Transport.write_burst malformed:** two os.write() calls: first b'\x06' pointer, second
  40 payload bytes → second transaction interprets payload[0] as register pointer, corrupts registers.
  Must be one 41-byte write (or true I2C_RDWR ioctl as docs claim); no I2C_RDWR/struct used at all
  (only I2C_SLAVE + os.write). Add fake-fd test asserting exactly one 41-byte write starting 0x06.
## P1
- **clean_stop FULL_OFF not real full-off:** writes ON=0/OFF=0; PCA9685 explicit full-off is OFF_H bit4
  (0x1000). Define FULL_OFF (ON=0, OFF=0x1000) constant/encoder; test OFF_H bit4 set for arm channels.
- **PowerSequencer.run writes nothing** (only sleeps/records); ServoLoop calls it but no staged hardware
  energisation; first frame delayed one period. Make sequencing drive actual outputs per stage (legs →
  left arm → right arm with real writes/gaps) or rescope; test staged writes order+gaps.
- **clean_stop not fault-tolerant:** any early write failure aborts remaining arm-off + sleep and masks
  original fault; make per-channel best-effort cleanup, aggregate/continue, preserve original exception,
  only if driver exists.
## P2
- INA260 sampled every 60 ms (16.7 Hz) not 20 Hz (condition now-last>=0.05 with 20 ms frames hits at
  0.06 intervals) — next-deadline scheduling; tighten test.
- ThrottlePoller.check() return ignored — throttling never affects control/log; implement response or
  surface/log.
- ServoWatchdog dead MODE2-only reassert branch (gate success already implies mode2==0x04); simplify or
  make reachable; test.
- init() writes PRESCALE while oscillator may be awake (datasheet requires SLEEP before PRESCALE, then
  wake/restart); use sequence or document chip evidence.
- Docs claim "raw I2C_RDWR / atomic 41-byte burst" not met by Linux impl; align docs or implement.
## P3
- test_channel_off_time tautology; no pulse-width assertions.
- ServoLoop first output delayed one frame after sequencing; no initial reference pose written.
- set_sched_fifo passes int (should os.sched_param(priority)); TypeError not caught.
- Notes: no accidental motor energise path in imports/tests; doctor probe fix correct (0x00/0x01/0xFE);
  SIGKILL note good.
