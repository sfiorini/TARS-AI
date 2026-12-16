# R7: Motion Control, Expressive Layering & Authoring Architecture for TARS-OS

> **Tags:** `[Verified]` = repo files, datasheets, or cited sources; `[Given]` = [`_partials-from-codex-run.md`](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md); `[Inferred]` = engineering recommendation.

## 1. Motion Representation

### Cross-Platform Survey

| System | Format | Interpolation | Layering / Time-Scale / Loops | Non-Coder UX |
|---|---|---|---|---|
| **Anki Vector/Cozmo** ([pycozmo](https://github.com/zayfod/pycozmo)) | FlatBuffers `.bin` / JSON `AnimClip` tracks (`LiftHeight`, `HeadAngle`, `BodyMotion`, `RobotAudio`, `FaceAnimation`) | Velocity-ramped per track (`trigger_time_ms`, `duration_ms`) | Parallel tracks; `[Given]` **audio-sample clock**; clip chaining | Medium (JSON ok; `.bin` needs tools) |
| **Reachy 2** ([reachy2-sdk](https://github.com/pollen-robotics/reachy2-sdk)) | `goto()` targets + `100 Hz` `send_goal_positions()` / `RecordedMove` | Min-jerk / spline (`goto`); dense samples (`RecordedMove`) | Parallel streams; time-scaled; VR/teleop capture | High capture; low raw `100 Hz` edit |
| **Petoi OpenCat** ([OpenCat](https://github.com/PetoiCamp/OpenCat)) | Fixed angle arrays (`Instinct.h`; `k` posture, `g` gait) | Firmware linear interp + IMU balance | `period`/`delay` gait loops; no additive mood | Low (C angle matrices) |
| **Otto DIY** ([OttoDIY](https://github.com/OttoDIY)) | Keyframes + `Oscillator` (`A`, `O`, `T`, `Ph`, `trim`) | Sine: `A·sin(ωt + Ph) + O + trim` | Mood scaling via `A`, `O`, `T`; native periodic loops | Medium (4-param gaits; weak poses) |
| **Spot Micro / OpenDog** | 12-pt Bézier foot curves + analytical IK | $C^2$ Bézier swing/stance | Velocity/yaw modulation over gait cycle | Low (IK math; poor TARS fit) |
| **Robotis Dynamixel** ([e-Manual](https://emanual.robotis.com)) | `.mtn` / `.mtnx` XML Pages, Steps, `Pause`, `mainSpeed` | Firmware trapezoidal ramp | Page links, `mainSpeed` scale, loops; override-only | High (GUI table), no additive stack |
| **ROS 2 `ros2_control`** ([joint_trajectory_controller](https://control.ros.org/master/doc/ros2_controllers/joint_trajectory_controller)) | `JointTrajectoryPoint` (`positions`, `velocities`, `accelerations`, `time_from_start`) | Linear ($C^0$), cubic ($C^1$), quintic ($C^2$) splines | Preemption + timestamp scaling; no emotion layer | Low (verbose YAML/messages) |
| **Blender Retargeting** ([Blender NLA](https://docs.blender.org/manual/en/latest/editors/nla/introduction.html)) | F-curves / NLA strips baked via *Visual Keying* to glTF/JSON | Cubic Bézier F-curves; baked samples | Full NLA layering, strip time-scale, repeats | Low for hobbyists; high for artists |

### Verdict & Format Recommendation

`[Verified]` Predecessor [`module_movementstore.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_movementstore.py) and [`movements_defaults.json`](/Users/stefano/Projects/TARS-AI/src/movements_defaults.json) store 33 sequential step lists (`left_height`..`right_hand`, `speed`, `hold_time`, `movement`). `play_steps()` runs `move_legs()` then `move_arm()` sequentially (blocking leg+arm overlap), holds a global `MOVING` lock, and calls `disable_all_servos()` after every clip—dropping torque and preventing emotion overlays.

**Move to declarative JSON v2 (`*.motion.json`)** with named poses, eased segments, joint masks, `add`/`override` blend modes, time-scaling, and `repeat` loops, migrating legacy `movements.json` via a one-time v1→v2 importer. `[Inferred]` JSON beats YAML at runtime because the browser studio edits/validates it natively without parser drift (optional YAML import/export can live in the CLI).

```json
{
  "version": 2,
  "units": "deg_offset",
  "reference": "arms_ready",
  "poses": {
    "center": {"right_forearm": 0},
    "out":    {"right_forearm": 18, "right_hand": 10},
    "back":   {"right_forearm": -14, "right_hand": -6}
  },
  "emotions": {
    "happy": {
      "delta": {"left_main": 4, "right_main": 4, "left_height": 3, "right_height": 3},
      "fade_ms": 650
    }
  },
  "clips": {
    "wave": {
      "requires": ["standing", "arms_ready"],
      "mask": ["right_forearm", "right_hand"],
      "blend": "add",
      "ease": "min_jerk",
      "clock": "audio_samples",
      "segments": [
        {"to": "out", "ms": 300, "mark": "stroke_start"},
        {"repeat": 2, "segments": [
          {"to": "back", "ms": 360},
          {"to": "out",  "ms": 360}
        ]},
        {"to": "center", "ms": 300}
      ]
    }
  }
}
```

---

## 2. The Control Loop & Hardware Architecture

`[Verified]` In [`module_servoctl.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_servoctl.py#L440-L959), motion stutters because: (1) `move_servos_synchronized()` steps every channel by `±1` integer (`0..600` = `3.33 µs/step`) rather than time-syncing joints, while `speed_factor=1.0` sets `base_delay=0.0`; (2) `3.33 µs` steps beat irregularly against PCA9685's `4.88 µs` tick grid; (3) `pca.channels[ch].duty_cycle` issues 10 separate I2C writes per frame from un-pinned Python `time.sleep()` loops.

`[Verified]` Per the [NXP PCA9685 datasheet](https://www.nxp.com/products/analog/interfaces/i2c-bus-icss/led-drivers/16-channel-12-bit-pwm-fm-plus-i2c-bus-led-controller:PCA9685):
- **50 Hz / 12-bit resolution:** `20,000 µs / 4096 = 4.88 µs/tick`. The `500–2500 µs` (`2.5%–12.5%` duty) hobby window spans only **~410 ticks** (`~0.44°/step` over `180°`), causing visible quantization stair-stepping on slow arcs; its internal `25 MHz` RC oscillator also has unspecified drift.
- **`MODE2` (`0x01`) & `MODE1` (`0x00`):** `OUTDRV=1` (`0x04`, totem-pole) is mandatory (`0x01` leaves servos silent; `0x0B`/`0x1E` glitches hi-Z); `OCH=0` latches all channels on I2C **STOP**. With `MODE1 AI=0x20` (auto-increment), `smbus2.write_i2c_block_data` caps at **32 bytes**, whereas 10 channels take `40` bytes (+1 reg `0x06` = `41` B), requiring `smbus2.i2c_msg.write` (`I2C_RDWR`) for **one atomic burst**.

### Verdict: Can I2C-over-Python Be Smooth?

**Yes for MVP hobby-servo smoothness; no for closed-loop compliance or sub-0.44° precision.** `[Verified]`/`[Inferred]` Because the PCA9685 generates PWM edges in silicon, Linux jitter (`1–10 ms`) does not corrupt pulse widths—it only jitters when setpoints latch. One **50 Hz `SCHED_FIFO` loop** evaluating float splines into a single **41-byte `i2c_msg` burst** removes OS mid-frame skew and `±1`-step judder down to the `4.88 µs` floor, though it lacks feedback and stays exposed to I2C chip-logic resets.

### Co-Processor Migration Path ("Pi Thinks, MCU Does PWM")

| Stage | Hardware | Protocol | Key Benefits |
|---|---|---|---|
| **MVP** | Keep PCA9685 (`0x40`) + INA260 (`0x41`) | `400 kHz` I2C, `41 B` `i2c_msg` @ `50 Hz` | Zero rewiring; interleave INA260 reads between frames |
| **V1.5 MCU** | **Pimoroni Servo 2040** ([pimoroni-pico](https://github.com/pimoroni/pimoroni-pico), RP2040 PIO) or **Pololu Maestro** ([0J40 docs](https://www.pololu.com/docs/0J40)) | USB-CDC / UART, **COBS + CRC-16** | Servo 2040 staggers PWM phases via PIO + reads rail current; Maestro runs hardware speed/accel ramps (`<200 ns` jitter). Skip Firmata & micro-ROS XRCE-DDS |
| **V2 Smart Bus** | **Feetech ST3215 / STS3215** ([lerobot](https://github.com/huggingface/lerobot)) or **Dynamixel XL330/XL430** | `1 Mbps` half-duplex TTL serial | 12-bit (`4096`) magnetic encoders, onboard PID + trapezoidal profiles, load/temp telemetry, `torque=0` lead-through |

**COBS Framing Sketch (V1.5, `[Inferred]`):**
```text
Pi->MCU (50 Hz): [seq:u16][mask:u16][ticks[10]:u16][oe:u8][crc16:u16] -> COBS -> 0x00
MCU->Pi (50 Hz): [seq_ack:u16][rail_mv:u16][rail_ma:i16][fault:u8][crc16:u16] -> COBS -> 0x00
```

---

## 3. Easing, Kinematics & Per-Servo Limit Model

1. **Minimum-Jerk (Discrete clips):** `[Verified]` Flash & Hogan (1985, [PubMed 4020415](https://pubmed.ncbi.nlm.nih.gov/4020415/), [DOI](https://doi.org/10.1523/JNEUROSCI.05-07-01688.1985)) minimize $\int_0^T \dddot{q}(t)^2\,dt$ ($\tau = \operatorname{clamp}(t/T, 0, 1)$):
   $$q(t) = q_0 + \Delta q\left(10\tau^3 - 15\tau^4 + 6\tau^5\right)$$
   $$\dot{q}(t) = \frac{\Delta q}{T}\left(30\tau^2 - 60\tau^3 + 30\tau^4\right), \quad \ddot{q}(t) = \frac{\Delta q}{T^2}\left(60\tau - 180\tau^2 + 120\tau^3\right)$$
   Peaks: $v_{\text{peak}} = 1.875\frac{|\Delta q|}{T}$, $a_{\text{peak}} = \frac{10}{\sqrt{3}}\frac{|\Delta q|}{T^2} \approx 5.7735\frac{|\Delta q|}{T^2}$.
2. **Cubic Ease-In-Out (Crossfades):** $s(\tau) = 3\tau^2 - 2\tau^3$.
3. **Critically Damped Spring-Damper (Emotion bias & interrupts):** `[Verified]` Lowe (*Game Programming Gems 4*, Ch. 1.10; Holden, [theorangeduck.com](https://theorangeduck.com)):
   $$\omega = \frac{2}{t_{\text{smooth}}},\quad x = \omega\Delta t,\quad e \approx \frac{1}{1 + x + 0.48x^2 + 0.235x^3}$$
   $$v_{k+1} = \big(v_k - \omega(v_k + \omega(q_k - q_{\text{tgt}}))\Delta t\big)e,\quad q_{k+1} = q_{\text{tgt}} + \big((q_k - q_{\text{tgt}}) + (v_k + \omega(q_k - q_{\text{tgt}}))\Delta t\big)e$$

**Per-Servo Limiter (`[Inferred]`):** Stretch segment duration $T_{\text{eff}} = \max\!\big(T_{\text{req}}, \max_i\frac{1.875|\Delta q_i|}{v_{\max,i}}, \max_i\sqrt{\frac{5.7735|\Delta q_i|}{a_{\max,i}}}\big)$ to keep joints synchronized. Every `20 ms`, clamp $\ddot{q}_i \in [-a_{\max,i}, a_{\max,i}]$, $\dot{q}_i \in [-v_{\max,i}, v_{\max,i}]$, and braking distance $q_i + \frac{\dot{q}_i|\dot{q}_i|}{2a_{\max,i}} \in [q_{\min,i}, q_{\max,i}]$.

---

## 4. Layered Expressive Motion & Co-Speech Alignment

- **Game Layering:** `[Verified]` [Unity Animation Layers](https://docs.unity3d.com/Manual/AnimationLayers.html) (`Override` vs `Additive` + Avatar Masks) and Unreal `Apply Additive` compose posture, mood, and gesture tracks cleanly.
- **Laban Effort:** `[Verified]` Knight & Simmons ([RO-MAN](https://api.semanticscholar.org/CorpusID:206547499), [CMU Thesis](https://doi.org/10.1184/R1/6716615)) scale `time_scale` (`[0.8, 1.25]`) and `amp_scale` (`[0.7, 1.2]`) from arousal/valence.
- **Prosody Alignment:** `[Verified]` McNeill (1992, *Hand and Mind*) locks beat gestures to pitch accents. `[Given]` Combining Anki Vector's **audio-sample clock** ($t = N_{\text{samples}}/f_s$), patched **Piper** phoneme timings, and [`HuggingFaceM4/reachy-gestures`](https://huggingface.co/HuggingFaceM4/reachy-gestures) (`<100 ms` on Pi CM4) triggers gestures per sentence and pins strokes to speech PCM (falling back to RMS energy onsets when timestamps lack).

```mermaid
flowchart TD
    TTS["TTS + Audio Sample Clock + Piper Phonemes"] --> CLK["Sample Clock (t = N / fs)"]
    SENT["Sentence Text / Reachy-Gestures ONNX"] --> L2["L2 Gesture / Beat (mask, 200ms fade)"]
    CLK --> L2
    EMO["Mood / Laban Effort"] --> L1["L1 Emotion Bias (add, 650ms spring)"]
    STATE["Posture / Gait FSM"] --> L0["L0 Base Pose (override)"]
    OSC["Idle Oscillator (0.25 Hz breath)"] --> L3["L3 Idle Life (add, ducked by L2)"]
    L0 --> MIX["50 Hz Layer Mixer"]
    L1 --> MIX
    L2 --> MIX
    L3 --> MIX
    MIX --> CLAMP["Soft Clamp + Slew Limiter + INA260 Guard"]
    CLAMP --> HW["41B I2C Burst (PCA9685) / COBS Frame (MCU)"]
```

| Layer | Mode | Weight / Crossfade | Priority & Clamp (`[Inferred]`) |
|---|---|---|---|
| **L0 Base Pose** | `override` | `w=1.0`, `300–500 ms` min-jerk | Below Safety only; legs (`ch 0–3`) locked while walking |
| **L1 Emotion Bias** | `additive` | `w_emo ∈ [0,1]`, spring `500–800 ms` | Scaled to `0.3` on legs during locomotion |
| **L2 Gesture / Beat** | `add` / masked `override` | `150–250 ms` cubic fade; `Skill > Speech > Idle` | Masked to arms/tilt during speech; `200 ms` fade on barge-in |
| **L3 Idle Life** | `additive` | Breath `±1° @ 0.25 Hz`; `0.25` weight under L2 | Zeroed when docked or near rail current budget |

Every `20 ms`: $q_{\text{raw},i} = q_{\text{L0},i} + w_{\text{emo}}\Delta q_{\text{L1},i} + \alpha_{\text{L2},i}\Delta q_{\text{L2},i} + w_{\text{L3},i}\Delta q_{\text{L3},i}$, clamped to `[q_min,i, q_max,i]` before slew limiting.

---

## 5. Authoring & Tuning Tooling

- **Desktop Suites ([Blender NLA](https://docs.blender.org/manual/en/latest/editors/nla/introduction.html), [Godot `AnimationPlayer`](https://docs.godotengine.org/en/stable/classes/class_animationplayer.html), Unreal Sequencer):** Powerful curve/NLA tooling (e.g., Pollen `reachy_mini_link`), `[Inferred]` but too heavy for casual non-coder tuning.
- **Browser 3D + Timeline ([Three.js `AnimationMixer`](https://threejs.org/docs/#api/en/animation/AnimationMixer), [Theatre.js](https://www.theatrejs.com/docs/latest)):** Zero-install web studio loading simplified GLBs from [`3d Printer Files/`](/Users/stefano/Projects/TARS-AI/3d%20Printer%20Files) for a full 10-DOF preview (fixing legs-only preview in [`movement_editor.js`](/Users/stefano/Projects/TARS-AI/src/www/static/js/movement_editor.js)).
- **Kinesthetic Lead-Through (Argall et al. 2009; Billard; Pollen Marionette):** `[Verified]` Requires `torque=0` backdrivable encoders—**impossible on hobby PWM servos**, unlocked only on V2 smart servos (`STS3215`/Dynamixel).
- **Pose Library + State Machine:** Named poses (`arms_ready`) + `requires` preconditions prevent self-collision.

**MVP UX:** Browser **Pose Palette + Track Timeline** with Three.js offline preview, gamepad/slider "Snapshot Pose" capture, TTS waveform beat `mark`s, and **`*.motion.json` (v2)** output. **Later UX:** Add `STS3215` torque-off lead-through capture (`50 Hz` samples fitted to min-jerk knots) and Blender NLA export.

---

## 6. Day-One Safety Requirements

`[Verified]` From [`docs/hardware.md`](/Users/stefano/Projects/TARS-AI/docs/hardware.md), [`module_servoctl.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_servoctl.py), [`module_battery.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_battery.py), and [`undervoltage_watchdog.py`](/Users/stefano/Projects/TARS-AI/tools/undervoltage_watchdog.py):

1. **Power Sequencing:** Never energize all 10 servos simultaneously; stagger wake (`legs → left arm → right arm`, `50–100 ms` steps) on the buck rail + `1000 µF` cap (never Pi 5V pin) to prevent servo-rail resets and Pi 5 brownouts.
2. **Stall & Undervoltage Guards:** Poll INA260 (`0x41`) at `20 Hz` between PWM bursts. `[Inferred]` Soft-abort (`disable_all_servos`) on sustained over-current (`>300 ms` above calibrated motion envelope -> inferred stall), `3S` LiPo cutoff (`10.5 V`), or `vcgencmd get_throttled & 0x1`.
3. **Post-Blend Soft Limits & Preconditions:** Clamp `[q_min,i, q_max,i]` and `(v_max,i, a_max,i)` *after* `L0+L1+L2+L3` summation; enforce `requires` limb clearances.
4. **Watchdog & `OE` Fail-Safe:** Keep `MODE1` (`0x20`) / `MODE2` (`0x04`) register repair; wire PCA9685 active-low `OE` to a Pi GPIO with external pull-up so daemon crashes float all outputs.

---

## 7. OSS Reuse & Do-Not-Use List

- **Reuse:** [`HuggingFaceM4/reachy-gestures`](https://huggingface.co/HuggingFaceM4/reachy-gestures) (`~118 MB` INT8 ONNX, `[Given]` `<100 ms` on Pi CM4, `22` said / `15` heard classes in [`reachy_mini_conversation_app`](https://github.com/pollen-robotics/reachy_mini_conversation_app)) mapped to TARS `L2` clips; `[Given]` Vector's audio-sample clock + Piper phoneme timings; `smbus2.i2c_msg`; Three.js `AnimationMixer`.
- **Do Not Use:**
  - **BEAT ([arXiv:2203.05297](https://arxiv.org/abs/2203.05297)), DiffSHEG ([arXiv:2401.04747](https://arxiv.org/abs/2401.04747)), EMAGE ([arXiv:2401.00374](https://arxiv.org/abs/2401.00374)):** `[Verified]` GPU-bound (`8–24 GB VRAM`) SMPL-X human generators—unusable on Pi 5 CPU and wrong 10-DOF morphology.
  - **Predecessor `±1`-tick `time.sleep()` loop** and global blocking `MOVING` lock.
  - **Pi 5 GPIO bit-banged PWM** (`RPi.GPIO`) — Linux scheduler jitter causes severe buzz.
  - **Firmata / full micro-ROS XRCE-DDS** for 10 channels — needless bloat vs COBS + CRC-16.
  - **Kinesthetic lead-through on hobby PWM servos** — no encoders, risks stripped gears.
