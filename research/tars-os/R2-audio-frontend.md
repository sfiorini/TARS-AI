# R2: TARS-OS Audio Front-End & Barge-In (Raspberry Pi 5, 8 GB, CPU-Only)

**Status:** Research & architecture spec (Dec 2026) · **Inputs:** [codex partials](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md), [inventory_2.md](/Users/stefano/Projects/TARS-AI/ai_plan/2026-11-10-reverted-work-inventory/inventory_2.md:35-128), [voice-conversation.md](/Users/stefano/Projects/TARS-AI/ai_plan/2026-12-13-tars-os-research/voice-conversation.md).

## Predecessor Diagnosis (Given)
Predecessor logs ([_partials-from-codex-run.md](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md:7-8), [inventory_2.md](/Users/stefano/Projects/TARS-AI/ai_plan/2026-11-10-reverted-work-inventory/inventory_2.md:39-43)) explain why barge-in failed:
1. Room floor (`0.0144–0.0158`) vs. speech (`0.0198`) yielded ~1.38× SNR while speaker bleed reached **0.65–0.80 full scale** (Silero VAD logged 0 detections).
2. Although [aec.py](/Users/stefano/Projects/TARS-AI/aec.py:308-344) installed PipeWire WebRTC AEC (`echo_cancel_source`/`echo_cancel_sink`), the app opened raw ALSA `hw:2,0` ([module_audio_devices.py](/Users/stefano/Projects/TARS-AI/src/modules/module_audio_devices.py:84-86)) and bypassed it.
3. Whole-sentence `sounddevice` writes played 2–3 s past cancel events ([inventory_2.md](/Users/stefano/Projects/TARS-AI/ai_plan/2026-11-10-reverted-work-inventory/inventory_2.md:119-124)).

---

## 1. Microphone Arrays & Pi 5 Compatibility

| Hardware | Bus | Onboard DSP | Pi 5 (2026) Status | Price & Stock | Barge-In Fit |
|---|---|---|---|---|---|
| **ReSpeaker XVF3800** ([wiki](https://wiki.seeedstudio.com/respeaker_xvf3800_usb_mic_array/), [product](https://www.seeedstudio.com/reSpeaker-USB-4-Microphone-Array-AI-Powered-XMOS-XVF3800-p-5942.html)) | USB UAC 2.0 / I2S | **XMOS XVF3800**: AEC, multi-BF, 360° DOA, dereverb, NS, 60 dB AGC | **Plug-and-play** USB | **~$54.90–$60.90**; stocked | **Best**: ~5 m range, 0% Pi DSP |
| **ReSpeaker Lite** ([wiki](https://wiki.seeedstudio.com/respeaker_lite/), [product](https://www.seeedstudio.com/reSpeaker-Lite-USB-2-Mic-Array-p-5900.html)) | USB UAC 2.0 / I2S | **XMOS XU316**: AEC, NS, IC, AGC; **no DOA** | **Plug-and-play** USB | **~$24.90**; stocked | **Best budget**: ~3 m linear |
| **ReSpeaker Mic Array v2.0** ([wiki](https://wiki.seeedstudio.com/ReSpeaker_Mic_Array_v2.0/)) | USB UAC | **XMOS XVF3000**: AEC, BF, DOA, NS | Works via USB | ~$64–$70; **legacy/EOL** | Superseded by XVF3800 |
| **ReSpeaker 2-Mic HAT v2.0** ([product](https://www.seeedstudio.com/ReSpeaker-2-Mics-Pi-HAT-V2-0-for-Raspberry-Pi-p-5918.html)) | GPIO I2S (`TLV320AIC3104`) | **None** (codec only) | Needs `respeaker-2mic-v2_0` DTS | ~$12.50–$16; stocked | Needs CPU SW AEC |
| **ReSpeaker 2-Mic v1 / 4-Mic HAT** ([2-mic](https://wiki.seeedstudio.com/ReSpeaker_2_Mics_Pi_HAT/), [4-mic](https://wiki.seeedstudio.com/ReSpeaker_4_Mic_Array_for_Raspberry_Pi/)) | GPIO I2S (`WM8960`/`AC108`) | **None** | **Broken OOTB** on RP1; 4-mic collapses TDM | Legacy / ~$10–$25 | **Avoid** on Pi 5 |
| **MATRIX Voice / Creator** | GPIO / FPGA | Legacy BF (dead stack) | **Incompatible** (32-bit/old kernels) | **Discontinued** | **Do not use** |
| **Jabra Speak 510** | USB UAC / BT | **Onboard DSP**: AEC, NS, 360° mic+spk | **Plug-and-play** USB | ~$100–$150 (~$50–$75 refurb) | Turnkey, bulky/costly |
| **Anker PowerConf S330** | USB-C | Claims DSP; Linux quirks | Stream-start clipping reported | ~$50–$70 | Needs SW AEC fallback |
| **Plain USB Mic** (Fifine K669B / USB PnP) | USB UAC | **None** | **Plug-and-play** USB | ~$10–$35 | Needs PipeWire AEC |

> **Hardware-AEC rule:** XMOS AEC cancels only TTS sent over the array's **own USB playback stream** ([XVF3800 wiki](https://wiki.seeedstudio.com/respeaker_xvf3800_usb_mic_array/)). TARS's speaker **must** wire to the XVF3800's 3.5 mm jack or 5 W / 4 Ω JST `LM48511` amp (or Lite's output); a separate speaker DAC starves the reference and forces software AEC.

* **BUY THIS:** **Seeed ReSpeaker XVF3800 (~$54.90 bare USB)** driving TARS's speaker via its 3.5 mm/JST output (4-mic multi-beamforming, 360° DOA for servo gaze, dereverb, hardware AEC).
* **Cheap Alternative:** **Seeed ReSpeaker Lite (~$24.90 USB)** (drops DOA, keeps ~3 m AEC/NS/AGC) — or keep a plain USB mic + speaker with PipeWire WebRTC AEC.

### Why Pi 5 Is Harder Than Pi 4 for ReSpeaker HATs
Pi 1–4 exposed SoC-native `bcm2835-i2s` under a unified `&i2s` device-tree node. On Pi 5 (`BCM2712`), GPIO/I2S moved behind the PCIe-attached **RP1 southbridge** ([RP1 datasheet](https://datasheets.raspberrypi.com/rp1/rp1-peripherals.pdf)), which splits I2S into separate `i2s_clk_producer` (master) and `i2s_clk_consumer` (slave) blocks ([raspberrypi/linux#5743](https://github.com/raspberrypi/linux/issues/5743)). Legacy [seeed-voicecard](https://github.com/respeaker/seeed-voicecard) overlays and HAT EEPROMs target `&i2s`, causing `I2S SYNC error!`, silent streams, or collapsed TDM channels on `AC108`. Fixing it requires custom RP1 `.dts` bindings or community forks ([HinTak/seeed-voicecard](https://github.com/HinTak/seeed-voicecard)); USB UAC 2.0 arrays bypass RP1 I2S completely.

---

## 2. Software AEC on ARM & Reference Capture

For plain USB mics or separate speakers, run AEC on the Pi 5 Cortex-A76:
* **PipeWire `libpipewire-module-echo-cancel` (`aec/libspa-aec-webrtc` — Recommended):** Wraps NEON-accelerated `libwebrtc-audio-processing` (v1/v2 AEC3 on Debian; [PipeWire docs](https://docs.pipewire.org/page_module_echo_cancel.html)) in C with zero Python GIL contention and graph-synchronized reference capture.
* **PulseAudio `module-echo-cancel` ([docs](https://www.freedesktop.org/wiki/Software/PulseAudio/Documentation/)):** Legacy stack superseded by PipeWire + `pipewire-pulse` on Raspberry Pi OS.
* **Python bindings:** [webrtc-noise-gain](https://github.com/rhasspy/webrtc-noise-gain) **has no AEC** (NS+AGC+VAD only); full Python AEC bindings require strict 10 ms framing and manual loopback capture that breaks under USB clock drift.
* **SpeexDSP ([repo](https://github.com/xiph/speexdsp)):** Lowest CPU, but linear adaptation degrades under speaker distortion and variable acoustic delay at 0.65–0.80 bleed.

**16 kHz vs. 48 kHz CPU (Estimated — per [_partials-from-codex-run.md](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md:9-10), no reliable Pi 5 mono benchmark exists):** Mono WebRTC AEC3 on Cortex-A76 is **estimated at ~3–6% of 1 core** (1–1.5% total CPU) at 48 kHz vs. **~1.5–3% of 1 core** at 16 kHz. Run PipeWire at native hardware rate (**48 kHz**) to avoid bidirectional graph resampling, then decimate capture 48→16 kHz once downstream.

**Reference capture:** `monitor.mode = false` creates `echo_cancel_sink` (where **all** TTS/earcons must play) synchronously paired with `echo_cancel_source`; `monitor.mode = true` taps the default sink monitor. Disable `webrtc.gain_control` (AGC upsets delay estimation on loud TTS) and test `webrtc.extended_filter = false` if echo tails ring.

---

## 3. Wake Word, Denoising & VAD (2026)

| Engine | License / Status | Custom `"Hey TARS"` | Pi 5 CPU / RAM | Living-Room Behavior |
|---|---|---|---|---|
| **sherpa-onnx KWS** ([repo](https://github.com/k2-fsa/sherpa-onnx)) | **Apache-2.0** | `keywords.txt` on 3.3M int8 Zipformer (~5 MiB); **no retraining** | **Est.** 3–8% 1-core (`RTF < 0.1`); ~50–80 MB | 160–320 ms chunks; tune per-phrase score |
| **openWakeWord** ([repo](https://github.com/dscripka/openWakeWord)) | MIT (`CC-BY-NC-SA` heads) | Piper TTS synthetic + huge negative audio → ONNX | **Est.** 2–6% 1-core (**~9% reported** in `wyoming-openwakeword`); ~30–70 MB | Pre-trained `<5%` FR, `<0.5/hr` FA; small custom sets hit 90+ FA/hr; tune ~0.40 + trigger frames |
| **microWakeWord** ([repo](https://github.com/kahrendt/microWakeWord)) | Apache-2.0 | Piper synthetic → INT8 TFLite | <2% 1-core; <20 MB | Built for ESP32-S3 MCUs; unneeded on Linux |
| **Porcupine** ([HA thread](https://community.home-assistant.io/t/fyi-picovoice-confirmed-free-tier-accesskeys-will-stop-working-after-june-30-2026/743455)) | Proprietary | `.ppn` + online AccessKey check | <2% 1-core | **Free Tier shut down June 30, 2026**; free keys dead |
| **Snowboy** ([repo](https://github.com/Kitt-AI/snowboy)) | **Dead** (2020) | Defunct servers | Legacy C++ | ~31.9% miss rate in Pi benchmarks |
| **Continuous ASR wake** ([Moonshine](https://github.com/moonshine-ai/moonshine) / Zipformer) | MIT / Apache-2.0 | Transcript match | **Est.** 25–50%+ continuous (`RTF < 0.3`) | Drives thermals toward 80 °C throttle; misfires on *"I told TARS…"* |

* **Recommendation:** Primary: **sherpa-onnx KWS** (`kws-zipformer-gigaspeech-3.3M` int8, Apache-2.0, zero retraining). Fallback: custom Piper-trained **openWakeWord** if acoustic A/B tests win in noisy living rooms.
* **VAD & Denoise:** Gate everything with **Silero VAD** ([repo](https://github.com/snakers4/silero-vad), ~2 MB ONNX). On plain mics, choose **either** WebRTC NS **or** **RNNoise** ([repo](https://github.com/xiph/rnnoise) / [LADSPA](https://github.com/werman/noise-suppression-for-voice), 48 kHz 10 ms frames) — never stack both. Skip **DTLN** ([repo](https://github.com/breizhn/DTLN), ~25–60% 1-core unquantized).

---

## 4. Front-End Chain & Pi 5 Resource Budget

```mermaid
flowchart LR
  MIC["Mic (48k USB or 16k XVF3800)"] -->|"~1% CPU (Est.)"| AEC["AEC + NS (XMOS 0% or WebRTC ~1-1.5% Est.)"]
  AEC -->|"48k->16k 3:1 <0.5% Est."| VAD["Silero VAD (16k, 32ms, <0.5% Est.)"]
  VAD -->|"speech"| KWS["sherpa-onnx KWS (16k, ~1-2% Est.)"]
  VAD -->|"awake / barge-in"| ASR["Moonshine Tiny Streaming (16k, ~10-20% Est.)"]
  ASR --> END["VAD + Turn Endpointing (<0.1% Est.)"]
  TTS["TTS / Earcons -> echo_cancel_sink"] -->|"sync ref"| AEC
```

*Resampling:* 48→16 kHz is an exact 3:1 decimation (`resample.quality = 4`, `<2%` 1-core Est.). Run AEC/RNNoise at 48 kHz and downsample once for 16 kHz VAD/KWS/ASR.

| Stage | Rate | RAM | Pi 5 CPU (% of 400%) | Latency | Basis |
|---|---|---|---|---|---|
| PipeWire + 3:1 resample | 48→16 kHz | ~15 MB | ~1.5% (~6% 1-core) | 10–21 ms | **Estimated** |
| WebRTC AEC3 + NS | 48 kHz | ~10 MB | ~1–1.5% (**0% XVF3800**) | 10 ms frame | **Estimated** |
| Silero VAD ONNX (`1 thread`) | 16 kHz | ~20 MB | <0.5% | <0.5 ms / 32 ms | **Estimated** |
| sherpa-onnx KWS (3.3M int8) | 16 kHz | ~50–80 MB | ~1–2% | 160–320 ms | **Estimated** |
| Moonshine Tiny (active only) | 16 kHz | ~180–250 MB | ~10–20% (0% idle) | **237 ms** finalize | **Measured** latency ([Moonshine](https://moonshine-voice.readthedocs.io/en/stable/using/benchmarks/)); CPU **Est.** |
| **Total Idle / Active Turn** | — | **~110 / ~350 MB** | **~4% idle / ~15–25% active** | — | **Estimated** (safe below 80 °C) |

---

## 5. Latency Budget & Pi 5 Limits

* **Wake → ack sound (`~180–350 ms`):** `sherpa-onnx` chunk (`160–320 ms`) + pre-opened chime (`10–30 ms`). **Achievable locally.**
* **End-of-speech → final transcript (`~400–550 ms`):** VAD pause (`150–300 ms`) + Moonshine finalization (`237 ms` measured). **Achievable locally.**
* **Transcript → first TTS audio (`~350–800+ ms`):** Cloud LLM TTFT (`~185–360 ms` Haiku, `~240–470 ms` GPT-4o-mini; Gemini text `400–1000+ ms`) + WebSocket TTS TTFB (`~128–280 ms` [Cartesia Sonic](https://cartesia.ai/blog/sonic), `~197–287 ms` [ElevenLabs Flash v2.5](https://elevenlabs.io/docs/developer-guides/models)) + Wi-Fi jitter.
* **What Pi 5 cannot hit & workarounds:** Cascaded `local STT → cloud LLM → cloud TTS` **cannot** hit sub-500 ms conversational turn-around (expect **0.75–1.35 s**), nor run local 3B LLM + neural TTS + DTLN without throttling. **Mitigation:** keep persistent WebSockets + prompt caching, stream LLM clauses straight to TTS (`max_buffer_delay_ms=0`), play a `<150 ms` local earcon/servo micro-ack on endpointing, and write TTS in `20–40 ms` PipeWire slices with instant abort (**≤100 ms** barge-in stop vs. 2–3 s tail).

---

## 6. Two Concrete Configurations

* **If you have a mic array (XVF3800 / Lite USB):** Plug TARS's speaker into the array's 3.5 mm/JST jack; skip PipeWire AEC/RNNoise; pin the array in `51-tars-audio.conf` and capture `tars_mic_raw` at `16 kHz` → `Silero VAD` → `sherpa-onnx KWS` → `Moonshine Tiny Streaming`.
* **If you have a plain USB mic (`~/.config/pipewire/pipewire.conf.d/60-echo-cancel.conf`):** Play **all** audio to `echo_cancel_sink`; read `echo_cancel_source`:
```hocon
context.modules = [{
  name = libpipewire-module-echo-cancel
  args = {
    library.name = "aec/libspa-aec-webrtc"
    monitor.mode = false
    node.latency = 480/48000
    aec.args = { webrtc.high_pass_filter = true webrtc.noise_suppression = true webrtc.gain_control = false webrtc.extended_filter = false }
    capture.props  = { node.name = "echo_cancel_capture"  target.object = "tars_mic_raw" node.passive = true }
    playback.props = { node.name = "echo_cancel_playback" target.object = "tars_spk_raw" }
    source.props   = { node.name = "echo_cancel_source"   media.class = "Audio/Source" priority.session = 3000 }
    sink.props     = { node.name = "echo_cancel_sink"     media.class = "Audio/Sink"   priority.session = 3000 }
  }
}]
```

---

## 7. USB Stability (`udev` + WirePlumber 0.5) & Do-Not-Use List

ALSA card indices (`hw:0,0` vs. `hw:2,0`) shift across boots. Pin devices in two layers (never use `udev SYMLINK` for ALSA):

1. **`/etc/udev/rules.d/99-tars-audio.rules`** (`<VID>`/`<PID>` via `udevadm info -a -p /sys/class/sound/cardX`, or `DEVPATH` if serials collide):
```udev
SUBSYSTEM=="sound", ACTION=="add|change", ATTRS{idVendor}=="<MIC_VID>", ATTRS{idProduct}=="<MIC_PID>", ATTR{id}="TARS_MIC"
SUBSYSTEM=="sound", ACTION=="add|change", ATTRS{idVendor}=="<SPK_VID>", ATTRS{idProduct}=="<SPK_PID>", ATTR{id}="TARS_SPK"
```
2. **`~/.config/wireplumber/wireplumber.conf.d/51-tars-audio.conf`** ([WirePlumber docs](https://pipewire.pages.freedesktop.org/wireplumber/daemon/configuration/alsa.html)) — pin node names and disable USB sleep clipping (`session.suspend-timeout-seconds = 0`):
```json
monitor.alsa.rules = [
  { matches = [{ node.name = "~alsa_input.*", alsa.id = "TARS_MIC" }],  actions = { update-props = { node.name = "tars_mic_raw", priority.session = 2500, session.suspend-timeout-seconds = 0 } } },
  { matches = [{ node.name = "~alsa_output.*", alsa.id = "TARS_SPK" }], actions = { update-props = { node.name = "tars_spk_raw", priority.session = 2500, session.suspend-timeout-seconds = 0 } } }
]
```

### Do-Not-Use List
* **Raw ALSA `hw:X,Y` / `plughw:` in app code:** Bypasses PipeWire AEC and causes exclusive USB lockouts.
* **ReSpeaker 2-Mic v1 / 4-Mic HATs on Pi 5:** Broken by RP1 split `i2s_clk_producer`/`consumer`; 4-Mic collapses channels.
* **MATRIX Voice / Creator:** Discontinued; 32-bit legacy kernel drivers only.
* **Picovoice Porcupine:** Free Tier shut down June 30, 2026; offline hobby keys fail startup check.
* **Snowboy:** Dead since 2020 (~31.9% miss rate).
* **`webrtc-noise-gain` as AEC:** NS+AGC+VAD only — zero echo cancellation.
* **Energy-gated barge-in, unquantized DTLN, or 24/7 ASR wake:** Energy fails at 1.38× SNR; DTLN/continuous ASR overheat Pi 5.
* **Anker PowerConf S330 & stacked NS:** S330 clips stream starts on Linux; stacking WebRTC NS + RNNoise warbles audio.
