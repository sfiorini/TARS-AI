# S2 evidence — PCA9685 servo control on the real robot

Robot on its back, legs free of the bench, servo rail on its own buck converter.
No accelerometer available, so smoothness is measured as **command continuity** (the sequence the
chip is actually told to produce) and **loop timing jitter** (how evenly those commands arrive).

## Chip state found on arrival (before any change)

| Register | Value | Meaning |
|---|---|---|
| `MODE1` (0x00) | **0x11** | auto-increment **OFF**, oscillator **asleep**, ALLCALL on |
| `MODE2` (0x01) | 0x04 | OUTDRV push-pull, OCH=0 — correct |
| `PRESCALE` (0xFE) | **30** | **196.9 Hz** — far outside the 50 Hz hobby-servo spec |
| channels 0–9 duty | 0 | no pulses; servos unpowered |
| INA260 | 12.70 V, 0.04 A | 3S pack healthy |

So the chip was left asleep, at the wrong PWM frequency, with the register mode that makes a burst
write corrupt. Nothing could move.

## Protocol validation (zero servo motion)

All channels commanded to no-pulse throughout, so nothing moved.

| Check | Result |
|---|---|
| init to 50 Hz | `PRESCALE=121` → **50.0 Hz**, `MODE1=0x20` (AI on, awake), `MODE2=0x04` |
| single 41-byte burst, 10 distinct values | read back all 10 correct (±2 µs quantisation) |
| **burst with auto-increment lost** (`MODE1=0x01`) | **every channel read back 0** — the documented corruption, reproduced |
| detection | `MODE1 & 0x20 == 0` identifies it |
| repair then repeat | burst correct again |
| burst cost | **3.84 ms/frame** |
| per-byte cost (the fork's method, 40 writes) | **12.70 ms/frame = 63 % of the 20 ms period** |

The bus is at ~100 kHz (41 bytes × 9 bits ≈ 3.7 ms), so 400 kHz would bring the burst under 1 ms.

## Motion test (one arm joint, ch4, ±100 µs, continuous trajectory)

| Metric | Value |
|---|---|
| frames | 121 |
| loop period | mean **20.00 ms**, p50 20.00, **p99 20.52**, max 20.53 |
| commanded step between frames | max **3.12 µs**, mean 1.67 µs |
| peak-to-peak excursion | 100 µs (≈9° on a 500–2500 µs / 180° servo) |
| current (INA260 @20 Hz) | max 0.09 A, mean 0.05 A, idle 0.03 A |
| failure handling | abort above 1.5 A; `finally` always zeroes all outputs |

**Conclusion:** a pure-Python 50 Hz loop with one atomic burst per frame holds the period to
**≤0.53 ms jitter (2.6 %)** with 3.84 ms of I2C inside it. No co-processor is required for MVP, which
matches the design's §3.1 decision and removes the Servo2040 from the critical path.

## Two defects found in the *test harness*, not the system

1. **Turnaround discontinuity.** The first version ran "out" then "back" as two independent
   min-jerk segments, each starting from neutral — so at the turnaround the command jumped **100 µs**
   in one frame. That is precisely the kind of instantaneous step the layer mixer's velocity limiter
   exists to prevent. Fixed by parameterising the return leg from the peak. Recorded because the real
   motion code must make the same guarantee.
2. **Cumulative-lag metric.** The first version measured `(now - t0) - i*PERIOD`, which reports
   accumulated drift, not per-frame jitter. Replaced with consecutive-timestamp deltas and p50/p99/max.

## Open item

Visual confirmation that the commanded joint actually moved (current draw is consistent with it, but
0.09 A also matches a disconnected servo). If nothing moved, the channel map needs sweeping before any
motion work continues.

---

# CORRECTIONS after Astra's spike review

## RETRACTED: "protocol validation with zero servo motion"

**False.** The protocol harness wrote 1500–1590 µs to **all ten channels** and then benchmarked 200
frames of simultaneous 1500 µs commands, twice. Every servo was energised. The shutdown also wrote
identical ON/OFF counts, which the NXP datasheet explicitly warns against. The initial probe reported
**ON** counters as duty cycles when duty is `OFF − ON`.

Consequence: the "nothing can move" statement in this file is withdrawn. Harmless only because the
robot was on its back. Any protocol-only test must have the servo rail **physically isolated**, must
encode `FULL_OFF` explicitly, and must read back the final state.

## RETRACTED: the "3.12 µs continuity" smoothness claim

That figure is **pre-quantisation** — it measures the float targets, not what the chip emits. Of the 121
frames, **78 of 120 transitions produce no register change at all** and **42 produce a single 4.88 µs
tick**. The commanded trajectory is coarser than reported.

## RETRACTED: the 40-individual-writes baseline

The predecessor uses Adafruit's `duty_cycle` setter, which writes a channel's register **pair**
together — not 40 independent byte writes. **12.70 ms/frame is an artificial baseline** and the
burst-versus-predecessor comparison has not actually been made. Burst feasibility (3.84 ms) stands;
the "smoother than the fork" conclusion does not.

## Also unproven

- **Reset recovery**: AI was checked only after zeroing; it cannot show corruption of every channel,
  detection *before* an unsafe write, or recovery of a live pose. `0x70` mask, MODE2 faults and the
  per-channel fallback were never exercised.
- **INA260 safety**: current was sampled every 5th frame = **10 Hz, not 20 Hz**; signed readings were
  treated as unsigned; and one unloaded arm moving ±100 µs says nothing about multi-joint motion,
  start-up peaks or battery sag. **No safety claim** can rest on it.

## Post-package-3 observation (2026-12-14): MODE2 is 0x00 on the robot

`tars-doctor` read the chip live and reported `MODE2 is 0o0` — not the `0x04` this spike wrote during S2.
`MODE1 = 0x20` and `PRESCALE = 121` survived, so the 50 Hz init is intact but the output-drive setting is
not. Either the chip partially reset, or the write did not persist across whatever happened after S2.

Consequences, both already in the design but now evidenced:
- **Every init must write `MODE2 = 0x04` explicitly** and the watchdog must re-assert it; never assume it
  persists.
- A doctor check for it is now load-bearing, and it correctly failed on the real robot rather than
  reporting a healthy board.


---

# CORRECTION (Astra, package-3 review): the MODE2 observation above is WITHDRAWN

The "MODE2 is 0x00" finding recorded above came from `tars-doctor`'s PCA9685 probe, and **that probe reads
the wrong register**. MODE2 is `0x01`; the probe read `0x06` — `LED0_ON_L`. Astra proved the confusion both
ways:

| Actual MODE2 | Actual LED0_ON_L | Probe verdict |
|---|---|---|
| 0x04 | 0x00 | **failed** |
| 0x00 | 0x04 | **passed** |

So the probe certified a misconfigured board and failed a correct one. My earlier inference that
"the chip partially reverted" is **unsupported and withdrawn** — nothing indicates MODE2 changed at all.

What stands from S2: the 50 Hz init, the atomic 41-byte burst, the auto-increment corruption, the detection
and repair path, and the 20.00 ms / 20.52 ms p99 loop timing. What does **not** stand is any claim about
the chip's current MODE2 value, because it was never correctly measured.

Lesson recorded: a probe that reads the wrong address still returns a plausible value. Every hardware check
needs its register/field identity asserted in a test, not just its pass/fail behaviour.
