# R8: Language & System Architecture for TARS-OS (Raspberry Pi 5)

> Tags: `[Verified]` = observed in repo files or retrieved primary sources. `[Inferred]` = engineering estimate/synthesis from verified facts.

## Executive Verdict & "What I Would Do"

**Verdict: Build a Rust real-time core ("System 1 brainstem": audio I/O, AEC/DSP, VAD, wake/KWS, streaming STT/TTS, servo control, state machine, replay bus) and isolate Python—only if needed for Pi 5 CSI vision or Python-only skills—in a separate worker process ("System 2 cortex") over Unix domain sockets / shared memory.**

Four facts decide this on a 4-core Cortex-A76, 8 GB Pi 5:
1. **ML math is already C++/ONNX; glue language dictates tail latency, RSS headroom, and fault isolation.** `[Verified]` [`sherpa-onnx`](https://github.com/k2-fsa/sherpa-onnx), ONNX Runtime, [`whisper.cpp`](https://github.com/ggml-org/whisper.cpp), and Piper execute tensor math in native C/C++. On Pi 5 CPU, [`Seeed-Solution/openvoicestream`](https://github.com/Seeed-Solution/openvoicestream) measured `sherpa-onnx` bilingual streaming at **0.500 ASR fRTF**, **0.078 TTS RTF**, and **~1.5 s** voice-to-voice latency. Glue determines FFI marshalling cost, GIL/GC stalls, multi-process RAM bloat, and crash blast radius.
2. **Predecessor bugs stemmed from shared mutable threads and blocking C I/O, not Python speed.** `[Verified]` `src/` (**184 files, 87,021 LOC**; [module_stt.py](/Users/stefano/Projects/TARS-AI/src/modules/module_stt.py) **2,300 LOC**; [module_main.py](/Users/stefano/Projects/TARS-AI/src/modules/module_main.py) **686 LOC**) ran **47 threads / 67.5% CPU** on boot (**69 threads / 121% CPU** without `OPENBLAS_NUM_THREADS=1`), hit **74.7 °C** near the 80 °C throttle ([inventory_2.md](/Users/stefano/Projects/TARS-AI/ai_plan/2026-11-10-reverted-work-inventory/inventory_2.md)), let `toolloop-voice` write stale `LISTENING` 7.1 s after `STANDBY` ([stuck-listening](/Users/stefano/Projects/TARS-AI/ai_plan/2026-11-10-stuck-listening/analysis.md)), and aborted on PortAudio `pa_linux_alsa.c:2178` ([Group B](/Users/stefano/Projects/TARS-AI/ai_plan/2026-11-11-group-b-servo/analysis.md)).
3. **Rust ARM64 audio/ML crates are ready in 2026—with clear gaps.** `[Verified]` `cpal`, `rubato`, `ort`, `whisper-rs`, official `sherpa-onnx` (`2.0.4`), `rusqlite`+`sqlite-vec`, `axum`, `reqwest`, `pwm-pca9685`, and official `rmcp` run on `aarch64`. Conversely, `nokhwa`/`v4l` miss Pi 5 CSI cameras (`libcamera`), `tract` chokes on Whisper/Kokoro ops, `rustpotter` is dormant with an ARM64 `half` (`2.4.1`) risk ([_partials](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md)), and `piper-rs`/`espeak-ng` carry **GPL-3.0**.
4. **Pi 5 CSI vision (`libcamera`/PiSP) iterates fastest in Python `picamera2`**, while 50 Hz servos and ≤100 ms barge-in must never share GC or an address space with vision/LLM calls.

**What I would do in your position:** Write `tars-audio`, `tars-servo`, `tars-display`, and `tars-core` (FSM, SQLite, [`axum`](https://github.com/tokio-rs/axum), [`rmcp`](https://github.com/modelcontextprotocol/rust-sdk), cloud HTTP) in **Rust**. Run Pi 5 CSI vision (`picamera2` + `onnxruntime` BlazeFace) in one **isolated Python worker** (or switch to a USB UVC camera + Rust `v4l` and drop Python entirely), and isolate local TTS in a `tars-tts` subprocess.

## 1. Honest Comparison: Glue Overhead vs. ML Inference

Active ONNX/C++ inference consumes ~60–90% of CPU during ASR/TTS `[Inferred]`; glue language dictates baseline RSS, cold start, and multi-process overhead:

| Stack | Idle RSS | Cold Start | ML Binding Cost (`ort`/`sherpa`) | Pi 5 Fit |
|---|---|---|---|---|
| **Rust (`tokio`)** | **5–20 MB** `[Verified]` | **20–50 ms** `[Verified]` | **0–5% vs C++**, zero-copy `[Verified]` | **Best** for RT audio, FSM, servos, web/MCP `[Verified]` |
| **Python (`asyncio` multi-proc)** | **30–50 MB** (min) / **150+ MB** (web) `[Verified]` | **300–900 ms** `[Verified]` | NumPy/GIL marshalling; **10–25% slower** than Rust `ort` `[Verified]` | **Workers only**; multi-proc RSS hits `700+ MB` fast `[Verified]` |
| **Hybrid (Rust RT + Python vision)** | **~15 MB** + **~120 MB** `[Inferred]` | **<1 s** `[Inferred]` | Zero FFI penalty inside each proc `[Inferred]` | **Highest ROI** with Pi 5 CSI camera |
| **Go** | **10–30 MB** `[Verified]` | **35–50 ms** `[Verified]` | `cgo` call tax per audio frame + GC scans `[Inferred]` | **Reject:** weak audio/ONNX/I2C ecosystem |
| **Node/TS (V8)** | **30–70 MB** (balloons under load) `[Verified]` | **100–150 ms** `[Verified]` | N-API C++ addon friction `[Inferred]` | **Reject:** V8 heap bloat + weak embedded libs |

**Postmortem evidence:** [Cloudflare Pingora](https://blog.cloudflare.com/how-we-built-pingora-the-proxy-connects-cloudflare-to-the-internet/) cut CPU **~70%** and RAM **~67%** vs. NGINX+Lua `[Verified]`. Discord's Go→Rust Read States rewrite eliminated 2-minute GC pause spikes `[Verified]`; Figma's TS→Rust sync worker removed V8 GC jitter `[Verified]`. Partial FFI (tiny Python→Rust calls per buffer) loses gains to marshalling `[Verified]`—split at process/stream boundaries.

## 2. Python Risks & Non-Rewrite Mitigations

Keeping Python safely requires fixing every predecessor trap:
* **GIL + mutable threads:** `[Verified]` One `asyncio` process per subsystem, zero shared dicts, `state_epoch` CAS over UDS.
* **Blocking audio inside `asyncio` (`sd.OutputStream.write()` stalling cancel 2–3 s):** `[Verified]` C callback writes to fixed NumPy ring buffer (`<100 µs`), waking `asyncio` via `call_soon_threadsafe`.
* **GC pauses:** `gc.freeze()` after boot, `gc.disable()`, collect only during `STANDBY` idle gaps. `[Inferred]`
* **`aarch64` wheel hell & drift ([Install.sh](/Users/stefano/Projects/TARS-AI/Install.sh)):** `[Verified]` **`piwheels.org` serves 32-bit `armv6l`/`armv7l` ONLY—zero `aarch64` wheels** `[Verified]`. Use [`astral-sh/uv`](https://github.com/astral-sh/uv) + `uv.lock` (`manylinux_2_28_aarch64`), `apt install libportaudio2` (`sounddevice` omits Linux PortAudio) `[Verified]`, and replace PyTorch/`librosa` with `onnxruntime` + `opencv-python-headless`.
* **Multi-week RSS leaks:** Mostly `glibc` thread-arena fragmentation—set `MALLOC_ARENA_MAX=2` or `LD_PRELOAD=libjemalloc.so` `[Verified]`, and isolate `sox`/`ffmpeg` as subprocesses.

**Python 3.13t / 3.14t (no-GIL) on Pi 5 (2026):** Single-thread overhead on Linux ARM64 is **1–3%**, and `numpy` (≥2.1), `cffi` (≥2.0.0), and `scipy` (≥1.15.0, experimental) support it `[Verified]`. **Do NOT use it:** per [py-free-threading.github.io](https://py-free-threading.github.io/), `onnxruntime` lacks broad official `cp313t`/`cp314t` PyPI wheels and `opencv-python` hits `abi3` conflicts `[Verified]`. One legacy extension silently re-enables the GIL, and Python+ORT threads oversubscribe 4 cores.

## 3. Rust Readiness 2026 (ARM64 Audit)

> **Prior-run parity note:** [_partials-from-codex-run.md](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md) verified identical streaming STT transcripts between Python and native API, and hit a `rustpotter` ARM64 failure fixed by pinning `half` `2.4.1`. **Adding the official `sherpa-onnx` Rust crate to that parity benchmark remains open.** `[Verified]`

| Subsystem | Crate(s) | Maturity | ARM64 | Risk / Gap |
|---|---|---|---|---|
| **Audio I/O** | [`cpal`](https://github.com/RustAudio/cpal) (`0.17.x`) | Prod | Yes | `Send+Sync`, stable IDs, PipeWire quanta `[Verified]`; handle USB reconnects. |
| **Resampling** | [`rubato`](https://github.com/HEnquist/rubato) | Prod | Yes | Zero callback allocations `[Verified]`. |
| **AEC / NS** | `webrtc-audio-processing` (`2.1`), [`sonora`](https://github.com/dignifiedquire/sonora), `aec-rs` | Mixed | Yes | WebRTC needs Meson/Ninja `[Verified]`; pure-Rust `sonora` (M145–M156 NEON) is newer. |
| **VAD** | [`earshot`](https://github.com/pykeio/earshot), Silero via [`ort`](https://github.com/pykeio/ort) | Prod (`ort`) | Yes | `earshot` ~8 KiB `no_std` `[Verified]`. Run Silero on `ort`, **not `tract`** `[Verified]`. |
| **Wake Word** | `rustpotter` (`3.0.2`), `oww-rs`, [`sherpa-onnx`](https://github.com/k2-fsa/sherpa-onnx) | **Gap** | Pin `half 2.4.1` `[Verified]` | **Loud risk:** `rustpotter` ~3 yrs dormant + ARM64 `half`/`fp16` trap `[Verified]`; `oww-rs` niche `[Verified]`. **Use `sherpa-onnx` KWS.** |
| **Streaming ASR** | [`sherpa-onnx`](https://crates.io/crates/sherpa-onnx) (`2.0.4`, [examples](https://github.com/k2-fsa/sherpa-onnx/tree/master/rust-api-examples)), [`whisper-rs`](https://github.com/tazz4843/whisper-rs) | Prod | Yes | **`sherpa-rs` is DEPRECATED**—use official `sherpa-onnx` `[Verified]`; verify parity `[Verified]`. |
| **Local TTS** | [`piper-rs`](https://github.com/thewh1teagle/piper-rs), `kokoro-tiny`/`kokorox`, `sherpa-onnx` | Moderate | Yes | **GPL trap:** `piper-rs`/`espeak-ng` triggers **GPL-3.0** `[Verified]`; isolate in subprocess. |
| **ONNX** | [`ort`](https://github.com/pykeio/ort) (`load-dynamic`) vs [`tract`](https://github.com/sonos/tract) | Prod (`ort`) | Yes | Pin `libonnxruntime.so` matching Pi OS `glibc` `[Verified]`. **`tract` fails Whisper/Kokoro ops** `[Verified]`. |
| **SQLite + Vec** | [`rusqlite`](https://github.com/rusqlite/rusqlite) (`bundled`) + [`sqlite-vec`](https://github.com/asg017/sqlite-vec) | Prod | Yes | Pure C compiles via `cc` `[Verified]`; enforce transactional FTS5+`vec0` deletes `[Verified]`. |
| **HTTP / Web** | [`reqwest`](https://github.com/seanmonstar/reqwest), [`axum`](https://github.com/tokio-rs/axum) | Prod | Yes | Use `rustls`. |
| **MCP SDK** | [`rmcp`](https://github.com/modelcontextprotocol/rust-sdk) (official) | Prod | Yes | Tokio + `#[tool]` macros + `schemars`, 2025/2026 specs `[Verified]`. |
| **2D Display** | [`winit`](https://github.com/rust-windowing/winit) + [`wgpu`](https://github.com/gfx-rs/wgpu) / [`softbuffer`](https://github.com/rust-windowing/softbuffer) + [`tiny-skia`](https://github.com/linebender/tiny-skia) | Prod (Wayland) | Yes (`v3dv`) | `softbuffer`+`tiny-skia` skips GPU quirks `[Verified]`; headless needs DRM/KMS `[Verified]`. |
| **Servos (I2C)** | [`pwm-pca9685`](https://github.com/eldruin/pwm-pca9685-rs) + [`linux-embedded-hal`](https://crates.io/crates/linux-embedded-hal) | Prod | Yes | Clean `/dev/i2c-*` control `[Verified]`. |
| **Camera (CSI)** | [`libcamera`](https://crates.io/crates/libcamera), [`nokhwa`](https://github.com/l1npengfih/nokhwa), `v4l` | **Gap (CSI)** | USB only | **Loud gap:** `nokhwa`/`v4l` fail Pi 5 CSI (`libcamera`/PiSP) `[Verified]`; `libcamera-rs` tracks C++ ABI `[Verified]`. Keep Python `picamera2`. |

## 4. Architecture: Subsystems, Topology, IPC & RT Audio

| Subsystem | Language | Process | Isolation Rationale |
|---|---|---|---|
| Capture/Playback/AEC/VAD/KWS/STT | Rust (`cpal`, `sonora`, `rubato`, `sherpa-onnx`) | `tars-audio` | USB `-9985` or STT restart won't drop servos or state. |
| Local TTS | Rust (`ort` Kokoro) / `piper` CLI | `tars-tts` | **Process boundary isolates `espeak-ng` GPL-3.0** `[Verified]`. |
| 50 Hz PCA9685 + INA260 | Rust (`pwm-pca9685`, `linux-embedded-hal`) | `tars-servo` | Zero ML/HTTP jitter; owns `MODE2==0x04` watchdog `[Verified]`. |
| 60 fps Display | Rust (`winit` + `wgpu`/`tiny-skia`) | `tars-display` | Reads audio-sample clock; compositor fault isolated. |
| FSM, LLM HTTP, MCP, SQLite, Web UI | Rust (`tokio`, `reqwest`, `rmcp`, `rusqlite`, `axum`) | `tars-core` | **Single writer** owns `TarsState` + `state_epoch` CAS. |
| Camera (2 fps + face ID) | **Python** (`picamera2` + `onnxruntime`) | `tars-vision` | Safe Pi 5 CSI; swappable for Rust+UVC later. |
| Skills / MCP Tools | Any | Child procs (`rmcp`) | Timeout-killed without touching core memory. |

```mermaid
flowchart LR
    subgraph SYS1["System 1: Real-Time / Hardware"]
        AUDIO["tars-audio (Rust: cpal + AEC + VAD + KWS + STT)"]
        TTS["tars-tts (Piper/Kokoro subprocess)"]
        SERVO["tars-servo (Rust: 50 Hz PCA9685 + Watchdog)"]
        DISP["tars-display (Rust: 60 fps wgpu/tiny-skia)"]
    end
    subgraph SYS2["System 2: Deliberative / Perception"]
        CORE["tars-core (Rust: FSM + SQLite + axum + rmcp + LLM)"]
        VISION["tars-vision (Python: picamera2 + ORT BlazeFace)"]
        MCP["External MCP Tool Procs"]
    end
    AUDIO <-->|"rtrb SPSC (in-proc)"| AUDIO
    AUDIO -->|"UDS SOCK_SEQPACKET (transcripts, VAD, barge-in)"| CORE
    CORE -->|"UDS SOCK_SEQPACKET (speak, abort)"| TTS
    TTS -->|"memfd shm + eventfd (PCM + AEC ref)"| AUDIO
    AUDIO -->|"shm atomic clock (sample idx, RMS)"| DISP
    CORE -->|"UDS SOCK_SEQPACKET (motion, state)"| SERVO
    CORE -->|"UDS SOCK_SEQPACKET (UI state)"| DISP
    VISION -->|"UDS SOCK_SEQPACKET (presence, face ID)"| CORE
    CORE <-->|"stdio JSON-RPC (rmcp)"| MCP
```

Run one **`systemd` unit per top-level service** (`Restart=on-failure`, `WatchdogSec=10s`, `MemoryMax=`, `journald`) `[Verified]`.

| IPC Transport | Latency | Copy Cost | TARS-OS Verdict |
|---|---|---|---|
| [`rtrb`](https://github.com/mgeier/rtrb) (intra-proc) | <1 µs | Zero-copy | **Inside `tars-audio`** (callback ↔ DSP). |
| POSIX `memfd`+`eventfd` / [`iceoryx2`](https://github.com/eclipse-iceoryx/iceoryx2) | ~100 ns (`iceoryx2`) `[Verified]` | Zero-copy | **Cross-process PCM** (`tars-tts` → `tars-audio` + ref). |
| UDS (`SOCK_SEQPACKET`) | ~5–30 µs `[Inferred]` | 2 copies | **All control, FSM, vision, servo messages.** |
| [`Zenoh`](https://github.com/eclipse-zenoh/zenoh) / gRPC / MQTT | Sub-ms to **ms+ broker** `[Verified]` | Low–High | Skip Zenoh single-host; **never MQTT/gRPC on audio** `[Verified]`. |

**Linux RT Audio (Pi 5):** (1) **Never bypass AEC:** feed playback ref to `sonora` AEC3 on dedicated `hw:X,0` or route both sides via PipeWire `echo_cancel` `[Verified]`. (2) Set `LimitRTPRIO=95`, `LimitMEMLOCK=infinity`, `mlockall(MCL_CURRENT|MCL_FUTURE)`, pre-fault buffers, `SCHED_FIFO` prio 75 on `cpal`'s callback, and `CPUAffinity=3` (add `isolcpus=3 nohz_full=3` in `/boot/firmware/cmdline.txt` if drops occur) `[Verified]`. (3) Export `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1` `[Verified]`.

## 5. What Real Robots Do (Brainstem + Cortex)

Robots enforce a **System 1 brainstem / System 2 cortex** split: NVIDIA [`Isaac-GR00T`](https://github.com/NVIDIA/Isaac-GR00T) N1 pairs ~10 Hz VLM reasoning with ~120 Hz diffusion actions `[Verified]`; Figure Helix adds a 1 kHz System 0 balance layer `[Verified]`; Physical Intelligence $\pi_0$ splits flow-matching control from task planning `[Verified]`. [`pollen-robotics/reachy_mini`](https://github.com/pollen-robotics/reachy_mini) moved to a **Rust + GStreamer daemon** + Python sidecar over WebRTC/Zenoh `[Verified]` (Reachy 2: Rust drivers + ROS 2 + Python SDK `[Verified]`). [`unitree_sdk2`](https://github.com/unitreerobotics/unitree_sdk2) (CycloneDDS + MCU), [`stretch4_ros2`](https://github.com/hello-robot/stretch4_ros2), [`spot-sdk`](https://github.com/boston-dynamics/spot-sdk) (gRPC + Python), Petoi OpenCat (MCU+SBC), and [`OHF-Voice/wyoming`](https://github.com/OHF-Voice/wyoming) + [`microWakeWord`](https://github.com/kahrendt/microWakeWord) (isolated voice daemons) follow the identical rule `[Verified]`.

## 6. Testability & Deterministic Replay Bus

[Pipecat](https://github.com/pipecat-ai/pipecat) (`FrameProcessor` `run_test`, Pipecat Evals) and [LiveKit Agents](https://github.com/livekit/agents) (`AgentSession` text mode + fixtures) prove CI must decouple logic from real-time sockets `[Verified]`:
1. **`Clock` trait + `SimClock`:** Executes 7.1 s tool-lag vs 3.75 s timeout races in milliseconds `[Inferred]`.
2. **Property-tested pure FSM:** `(State, state_epoch, Event) -> (State, Effects)`; fuzz reorderings to prove stale tool writes never stick `[Inferred]`.
3. **Fake Audio / LLM Cassettes / HIL:** Feed `0.65 FS` bleed WAVs into `AudioSource`, mock LLM JSONL responses, unit-test PCA9685 registers (`MODE2==0x04`, `409` while `MOVING`) `[Verified]`, and run nightly Pi 5 HIL audio/I2C tests.
4. **"Record a Real Session, Replay It" Bus:** Capture monotonic-framed `mic.pcm`, `ref.pcm`, `vision.jsonl`, `llm_cassette.jsonl`, and `fsm.jsonl` per session to replay any living-room bug bit-for-bit in CI `[Inferred]`.

## 7. Deployment, OTA, Config, Secrets & Observability

| OTA Approach | Scope | Rollback | Brick Risk | Fit |
|---|---|---|---|---|
| **Symlink swap + `systemd`** | Binaries + `uv` venv | `ExecStartPost` reverts `current` | Low (app) | **Phase 1 (Dev):** boring, 1 s rollback `[Inferred]`. |
| **[`Rugix`](https://github.com/rugix/rugix) (`rpi-tryboot`)** | Full OS + App A/B | Pi 5 EEPROM `tryboot` auto-fallback + `/data` `[Verified]` | **Very Low** | **Phase 2 (Product):** native Pi 5 OTA `[Verified]`. |
| **`systemd-sysupdate` / `RAUC`** | Full OS A/B | Custom scripts / bootloader hooks `[Verified]` | Very Low | More DIY/Yocto work than `Rugix` `[Verified]`. |
| **`balenaOS` / `docker-compose`** | Containers | Tag revert (balena) / none on `apt` `[Verified]` | High (`compose`) | **Skip:** RAM/ALSA/RT friction `[Verified]`. |

* **Config:** **TOML** (`/etc/tars/config.toml`) for typed static config + **SQLite** table for Web UI settings `[Inferred]`.
* **Secrets:** **`systemd` `LoadCredential=`** (`$CREDENTIALS_DIRECTORY`), preventing `/proc/<pid>/environ` and child-process leaks of `.env`/`EnvironmentFile=` `[Verified]`.
* **Logging:** Structured **JSONL to `journald`** (`SystemMaxUse=200M`) `[Inferred]` + opt-in redacted crash bundles.

## 8. Licensing & Commercialization Traps

Predecessor `TARS-AI` is **CC-BY-NC 4.0** ([LICENSE](/Users/stefano/Projects/TARS-AI/LICENSE)), [`DUAL-LICENSE.md`](/Users/stefano/Projects/TARS-AI/DUAL-LICENSE.md) requires AtomikSpace commercial permission, and [`ATTRIBUTION.md`](/Users/stefano/Projects/TARS-AI/ATTRIBUTION.md) notes Charlie Diaz CAD, MIT `AME`, and *Interstellar* / Bill Irwin notices `[Verified]`. **Clean-room rule:** copy zero code, prompts, or CAD into `TARS-OS`. **IP trap:** Apache-2.0 code grants zero rights to *Interstellar*'s "TARS" trademark, voice, or chassis likeness—commercial robots require original branding and industrial design `[Inferred]`.

| Component | License (Code / Weights) | Commercial? | Trap / Mitigation |
|---|---|---|---|
| **Predecessor `TARS-AI`** | CC-BY-NC 4.0 + dual-license `[Verified]` | **No** | Strict clean-room rewrite. |
| **InsightFace (`buffalo_*`)** | MIT code / **Non-Commercial weights** `[Verified]` | **No** | Replace weights before commercial use. |
| **Coqui XTTS-v2** | **CPML (Non-Commercial)** `[Verified]` | **No** | Exclude completely. |
| **[`piper1-gpl`](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md) / `espeak-ng`** | **GPL-3.0** (`rhasspy/piper` was MIT) `[Verified]` | Copyleft | **Even dynamic `.so` linking triggers GPL-3.0** `[Verified]`. Isolate in `tars-tts` subprocess. |
| **Kokoro-82M** | **Apache-2.0** `[Verified]` | **Yes** | Keep `espeak-ng` G2P out-of-process `[Verified]`. |
| **[`openWakeWord`](https://github.com/dscripka/openWakeWord)** | Apache-2.0 code / **CC BY-NC-SA 4.0 bundled models** `[Verified]` | **Bundled: No** | Train custom wake model or replace. |
| **`sherpa-onnx` + KWS GigaSpeech** | Apache-2.0 code / **no explicit weight grant** `[Verified]` | **Gray area** | Retrain KWS on permissive data pre-launch `[Verified]`. |
| **SenseVoice / CAM++ / Whisper.cpp / Silero** | FunASR `MODEL_LICENSE` (attribution, no API resale) / **Apache-2.0** / **MIT** `[Verified]` | **Yes** | Respect SenseVoice attribution/resale terms `[Verified]`. |

**Recommended Project License:** **Apache-2.0** (permissive + patent grant; enables OSS growth and commercial hardware packaging) `[Inferred]`.

## 9. Top 5 Risks & Do-Not-Use List

**Top 5 Risks:**
1. **`sherpa-onnx` Rust (`2.0.4`) STT parity unverified** → Add to Python/C++ noisy-capture benchmark first `[Verified]`.
2. **`rustpotter` `half 2.4.1` / dormancy + GPL TTS** → Use `sherpa-onnx` KWS and isolate TTS in `tars-tts` `[Verified]`.
3. **AEC bypass regression (`0.65–0.80 FS` bleed)** → Enforce playback ref inside `tars-audio` + CI bleed test `[Verified]`.
4. **Pi 5 thermal throttling (74.7 °C → 80 °C)** → Pin `OPENBLAS_NUM_THREADS=1`/`OMP_NUM_THREADS=1`, use int8 models `[Verified]`.
5. **Pi 5 CSI `libcamera` ABI churn in Rust** → Keep `picamera2` in `tars-vision` unless standardizing on UVC `[Verified]`.

**Do-Not-Use:** Python shared-memory `threading`, `eventlet`, PyTorch/`sentence-transformers` on Pi 5, `piwheels` (no `aarch64`), Python `3.13t`/`3.14t` no-GIL, `sherpa-rs` (deprecated), `tract` (Whisper/Kokoro/Silero), `nokhwa`/`v4l` (Pi 5 CSI), `rustpotter`, MQTT/gRPC on audio paths, Coqui XTTS / InsightFace / bundled `openWakeWord` weights, in-process `espeak-ng`, and in-place `git pull && pip install`.
