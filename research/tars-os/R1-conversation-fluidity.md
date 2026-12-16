# R1: Fluid Multi-Turn Voice Conversation Loop & Deterministic State Machine for TARS-OS

> **Epistemic key:** **`[Verified]`** = directly observed in upstream repos, papers, docs, or TARS-AI files/measurements inspected in this session. **`[Estimate]`** / **`[Inferred]`** = engineering projection lacking a direct Pi 5 hardware measurement.

---

## 1. Executive Summary & Problem Diagnosis

TARS-OS targets a CPU-only **Raspberry Pi 5 (8 GB, 4x Cortex-A76)** driving 10 PCA9685 servos, an INA260 battery monitor, USB mic/speaker, small display, and Pi CSI camera, keeping front-end audio/speech local while calling cloud LLM/TTS APIs (plus local Piper TTS fallback).

The 87k-line threaded Python predecessor suffered three user-reported symptoms—flaky wake/ASR, interrupting human-to-human speech, and excessive wake-word repetition—from one coupled architecture flaw:

1. **Corrupted front-end signal (`[Verified]`):** Logs in [inventory_2.md](/Users/stefano/Projects/TARS-AI/ai_plan/2026-11-10-reverted-work-inventory/inventory_2.md#L35-L44) and [inventory.md](/Users/stefano/Projects/TARS-AI/ai_plan/2026-11-10-reverted-work-inventory/inventory.md#L350-L358) show room noise `0.0144–0.0158` vs. speech `0.0198` (**1.38× SNR**, broadband 1–3 kHz noise peaking at 2482 Hz) and speaker bleed **`0.65–0.80` full scale** (`0.65%` clipped). Silero VAD scored **0 detections**. Although PipeWire WebRTC AEC was installed (`/etc/pipewire/pipewire.conf.d/echo-cancel.conf`), the app opened raw ALSA `hw:2,0` directly, bypassing AEC, while [aec.py](/Users/stefano/Projects/TARS-AI/aec.py#L12-L13) normalized TTS to `1.0`, multiplied by `1.5` (clipping), and applied `13.0×` software mic gain.
2. **No addressee or session model (`[Verified]`):** [module_state.py](/Users/stefano/Projects/TARS-AI/src/modules/module_state.py#L19-L25) defines only five states (`BOOTING`, `STANDBY`, `LISTENING`, `THINKING`, `TALKING`), missing `ATTENDING`, `FOLLOW_UP`, and speaker/presence gating.
3. **Thread races & blocking playback (`[Verified]`):** Any thread could call `set_tars_state()`, forcing `restore_state_if_owned()` workarounds, while whole-sentence `sd.OutputStream.write()` calls caused **2–3 s** cancel overhang ([inventory_2.md](/Users/stefano/Projects/TARS-AI/ai_plan/2026-11-10-reverted-work-inventory/inventory_2.md#L119-L124)).

**Recommendation:** Route audio through PipeWire WebRTC AEC3, run local speech models via **`sherpa-onnx` + `Smart Turn v3` + `Moonshine Tiny Streaming`**, and govern turns with a **single-threaded, pure event-driven state machine**—not a heavyweight WebRTC/telephony framework.

---

## 2. Ranked Frameworks & Engines Comparison

Evaluated for one household room session on **Pi 5 CPU-only (8 GB)** leaving compute headroom for servos, display, and optional 5 Hz vision.

|Rank|Framework / Engine|Provides (Transport, VAD, Turn, Interruption)|License (`[Verified]`)|Key Deps|Pi 5 CPU/RAM Verdict & Reason|
|---|---|---|---|---|---|
|**1**|[sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) *(toolkit)*|No transport; built-in **Silero/TEN VAD**, Zipformer KWS, Moonshine/Zipformer ASR, **3D-Speaker** ID, Piper TTS, resampler. App owns turns/barge-in.|Apache-2.0|C++ ONNX Runtime; zero PyTorch|**Best local engine** (`[Verified]` CPU-first; `[Estimate]` ~150–400 MB RSS): C++ DSP avoids Python GIL contention underneath our state machine.|
|**2**|[Pipecat](https://github.com/pipecat-ai/pipecat)|`LocalAudioTransport` (PyAudio, **no AEC**), WebRTC/WS; Silero VAD; **`LocalSmartTurnAnalyzerV3`**; `InterruptionFrame` flushes LLM/TTS/queues; `WakePhraseUserTurnStartStrategy`.|BSD-2-Clause|`asyncio`, `pyaudio`/`portaudio19-dev`, `onnxruntime`|**Viable fallback** (`[Estimate]` fits 8 GB): great `InterruptionFrame` model & Smart Turn creator, but PyAudio lacks AEC and wake checks post-ASR text.|
|**3**|[Wyoming](https://github.com/OHF-Voice/wyoming) *(protocol)*|TCP + JSONL + PCM events (`wake`, voice, transcript). Satellites run VAD/ASR/TTS; client owns playback.|MIT|Python `asyncio`|**Light IPC boundary** (`[Verified]` tiny protocol): no conversation controller; optional bridge to Home Assistant satellites.|
|**4**|[LiveKit Agents](https://github.com/livekit/agents)|WebRTC rooms; Silero VAD; `TurnDetector` (`v1-mini`/`v1.1` INT8 ONNX ~396 MB); `SpeechHandle` + `AudioOutput.clear_buffer()`; adaptive interruption.|Apache-2.0 code; **restricted `MODEL_LICENSE`** (LiveKit-only)|Python/Node, LiveKit WebRTC/SFU worker, `onnxruntime`|**Overweight / mismatched** (`[Verified]` adaptive interruption calls **LiveKit Cloud**, falling back to VAD offline): SFU rooms are overkill; model license bans standalone reuse.|
|**5**|[Vocode](https://github.com/vocodedev/vocode-core)|Mic/telephony/WS; provider VAD/endpointing; interrupt broadcast.|MIT|Poetry, telephony/cloud SDKs|**Skip** (`[Verified]` light only cloud-offloaded; aging activity since mid-2024): omits local AEC, KWS, speaker ID, and audio recovery.|
|**6**|[TEN Framework](https://github.com/TEN-framework/ten-framework)|RTC/WS graph; **TEN VAD** (Apache-2.0); `ten-turn-detection` (Qwen2.5-based); flush routing.|**Modified Apache-2.0** (bans Agora competition & **bans End-User devices**)|Docker, Node 18+, C++/Python; min 2 cores/4 GB; GPU turn example|**Disqualified** (`[Verified]` license ban + GPU turn model): cannot ship on end-user hardware. Reuse standalone **TEN VAD** (Apache-2.0) instead.|
|**7**|[RealtimeVoiceChat](https://github.com/KoljaB/RealtimeVoiceChat)|Browser WS + FastAPI; Silero/WebRTC VAD; `turndetect.py` (DistilBERT); `RealtimeSTT`/`TTS`.|Apache-2.0|PyTorch, Faster-Whisper, DistilBERT, Coqui/Kokoro, CUDA|**Too heavy — Reject** (`[Verified]` targets 8–16+ GB CUDA GPU): full PyTorch + Whisper + DistilBERT starves Pi 5 CPU/thermals.|
|**8**|[Moshi](https://github.com/kyutai-labs/moshi) *(Kyutai)*|Full-duplex WS/Opus + 24 kHz Mimi codec; learned overlap (~200 ms on L4 GPU).|MIT/Apache-2.0 code; **CC-BY 4.0 weights**|~7.6B params; PyTorch ~24 GB VRAM (~4–8 GB quantized)|**Too heavy — Reject** (`[Verified]` GPU/MLX required): impossible in real time on Cortex-A76.|
|**9**|[OpenAI Realtime](https://platform.openai.com/docs/guides/realtime-vad) / [Gemini Live](https://ai.google.dev/gemini-api/docs/live-guide)|WebRTC/WS 24 kHz PCM; OpenAI `server_vad`/`semantic_vad` (`interrupt_response`); Gemini `ActivityStart`/`End` + `START_OF_ACTIVITY_INTERRUPTS`.|Proprietary cloud|Thin WS/WebRTC client|**Wrong boundary** (`[Verified]`): always-on server VAD streams all room speech off-device, leaking background chat. **Borrow event semantics only.**|

---

## 3. Architecture Recommendation: Custom Deterministic Core

**Write a small (~400–600 line) pure event-driven conversation state machine in TARS-OS atop `sherpa-onnx`, PipeWire WebRTC AEC3, `Smart Turn v3`, `Moonshine Tiny Streaming`, and `Piper`.** Reject Pipecat, LiveKit, TEN, Vocode, RealtimeVoiceChat, and Moshi as the core runtime.

**Justification:** TARS-OS orchestrates a physical robot—10 servos needing audio-sample gesture/lip clocks, INA260 telemetry, local display, CSI vision, and USB audio supervision—not WebRTC rooms or telephony trunks. Building on Pipecat still forces replacing `LocalAudioTransport` (no AEC), replacing `WakePhraseUserTurnStartStrategy`, and adding speaker/gaze fusion. Owning a pure reducer `(State, Event, now_ms) -> (NewState, Effects)` eliminates multi-thread races outright while supporting deterministic `pytest` replay. Selectively borrow **Pipecat's `InterruptionFrame` cascade** (simultaneous LLM/TTS/queue abort) and **LiveKit's `SpeechHandle` epoch cancellation** (`clear_buffer()` + `clear_user_turn()`).

---

## 4. The Hard Problem: Addressee-Detection Pipeline on Pi 5

TARS-OS must keep four checks independent: **Is there speech? → Addressed to TARS? → Turn finished? → Stop playback?**

### Practical & Academic Prior Art `[Verified]`
- **Alexa & Amazon DDSD:** *Follow-Up Mode* keeps an ~5 s window; *Conversation Mode* fuses audio + vision. Mallidi et al. ([arXiv:1808.02504](https://arxiv.org/abs/1808.02504)) reported **20.1% EER** using 1-best ASR text embeddings alone (acoustics `10.9%`, decoder `9.3%`), dropping to **5.2% EER** via acoustic + decoder + text fusion.
- **Google Assistant:** *Continued Conversation* waits ~8 s post-reply; [*Look and Talk*](https://research.google/blog/look-and-talk-natural-conversations-with-google-assistant/) drops the wake word only within **<5 ft (1.5 m)** with direct gaze, lip activity, and Face/Voice Match.
- **Apple LLM DDSD:** ([machinelearning.apple.com](https://machinelearning.apple.com/research/llm-device-directed-speech-detection)) Fuses audio encoders, ASR uncertainty, and prior query context, reducing follow-up false alarms ~20–40%.
- **Multiparty HRI:** [Richter et al. (2016)](https://clp.ling.uni-potsdam.de/bibliography/Richter-2016/) combined gaze direction and lip movement to isolate robot-directed speech; Sheikhi & Odobez (Idiap/EPFL) combined head-pose Visual Focus of Attention (VFOA) with dialogue-state priors.

### Mechanism Evaluation
- **Wake-word + follow-up window (Core):** Neural KWS guards idle rooms; time-bounded `FOLLOW_UP` removes repeated wake words.
- **Always-on ASR + name spotting / QbyE KWS (Reject as idle gate):** Transcript name-spotting falses on third-person mentions (*"I asked TARS yesterday"*) and wastes CPU. Query-by-Example KWS ([Kim et al. 2019, arXiv:1910.05171](https://arxiv.org/abs/1910.05171); [RustPotter](https://github.com/GiviMAD/rustpotter)) enables audio template enrollment, but legacy templates failed at low SNR and RustPotter hit an ARM64 `half` 2.4.1 build pin (`[Verified]` in [_partials-from-codex-run.md](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md#L35-L36)).
- **Ephemeral speaker verification vs. diarization (Use verification):** Diarization clusters anonymous tracks without identifying addressee; ephemeral verification captures an embedding from the wake turn and checks follow-up cosine similarity without enrollment.
- **Camera gaze/proximity (Modifier, never standalone wake):** Tracks `face_count` (`0`, `1`, `≥2`) and facing angle; never opens a session on sight alone.
- **Semantic addressee filter (Local follow-up check):** Matches pending-question answers/continuations and blocks **other-human vocatives** (*"Hey Alex, pass the salt"* fails even on an exact voice match).

### Recommended Pi 5 Addressee Pipeline

|Stage|Model / Component|Size / Params|Latency / CPU|Role & Gate|
|---|---|---|---|---|
|**0. Front-end**|PipeWire `libpipewire-module-echo-cancel` (**WebRTC AEC3**)|System C++ DSP|`10–21.3 ms` block; **`[Estimate]` 5–15% 1 core**|Always-on echo + noise cleanup before KWS/VAD.|
|**1. Wake (IDLE)**|`sherpa-onnx` **Zipformer GigaSpeech KWS** *(alt: custom [openWakeWord](https://github.com/dscripka/openWakeWord), bundled heads CC BY-NC-SA 4.0)*|`3.3M` params (~6 MB int8: 4.6 MB enc, 1.1 MB dec) `[Verified]`|`160–320 ms` chunks `[Verified]`; `<10%` 1 core `[Estimate]`|Always-on `"Hey TARS"` trigger; retains 1.5 s pre-roll PCM.|
|**2. Candidate ASR**|[Moonshine Tiny Streaming](https://github.com/moonshine-ai/moonshine) *(fallback: `whisper.cpp tiny`, 75 MiB / ~273 MB RAM)*|`~26–34M` params `[Verified]`|**237 ms** Pi 5 finalization `[Verified]`|Runs **only** in `LISTENING`/`FOLLOW_UP`. Rejected text never hits cloud LLM.|
|**3. Speaker ID**|`sherpa-onnx` **3D-Speaker CAM++** (`3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx`)|~29.6 MB `[Verified]`|`<50–100 ms` on ≥1.2 s voiced `[Estimate]`|Cosine match vs. `anchor_embedding`; `<1.2 s` → `UNKNOWN`.|
|**4. Vision (5 Hz)**|**BlazeFace short-range** (`128×128`) or **YuNet** + `solvePnP`|~230 KB TFLite `[Verified]`|`15–25 ms` (BlazeFace) / `25–50 ms` (YuNet) + `<5 ms` PnP `[Estimate]`|`face_count`, proximity, yaw/pitch (`>600 ms` stale → `UNKNOWN`).|
|**5. Policy Gate**|Local slot/vocative rules + **Smart Turn v3**|<1 MB rules + 8 MB ONNX|`<5 ms` + `~30–80 ms` Smart Turn `[Estimate]`|Accepts wake, tap, or valid continuation; drops side chatter silently.|

---

## 5. Endpointing, Turn-Taking & Barge-In Done Right

### VAD & End-of-Turn Comparison (2026)

|Engine|Architecture & Size|Latency / CPU|Pi 5 Verdict|
|---|---|---|---|
|**webrtcvad**|GMM DSP (`0 KB`) `[Verified]`|`<0.1 ms` `[Verified]`|Reject: latches onto room noise (`[Verified]`).|
|**Silero VAD**|DNN (~309K params, ~2 MB ONNX, MIT) `[Verified]`|`<1 ms/chunk`, RTF `0.001–0.01` `[Verified]`|Solid fallback; slight tail release lag.|
|**TEN VAD** *(via `sherpa-onnx`)*|Neural ONNX (`~306 KB` lib, Apache-2.0) `[Verified]`|Sub-ms/chunk, RTF `~0.013–0.015` `[Verified]`|**Best primary VAD:** faster speech-to-silence dropoff (`[Verified]`).|
|**Smart Turn v2**|Wav2Vec2 (`94.8M` F32, ~360 MB, BSD-2-Clause) `[Verified]`|`~410 ms` 16-core x86 `[Verified]`|Too heavy for Pi 5 CPU.|
|**[Smart Turn v3](https://github.com/pipecat-ai/smart-turn)** (`LocalSmartTurnAnalyzerV3`)|Whisper Tiny encoder (**8M INT8 ONNX, ~8 MB**, BSD-2-Clause) `[Verified]`|`~12 ms` server / `~50–60 ms` low-cost CPU `[Verified]`; `~30–80 ms` Pi 5 `[Estimate]`|**Best 2026 Pi 5 EOT model:** run on VAD pauses (`16 kHz` PCM) to separate `"um..."` from turn completion.|
|**[LiveKit Turn Detector](https://huggingface.co/livekit/turn-detector)**|Qwen2.5-0.5B distilled INT8 ONNX (`~396 MB`, restricted `MODEL_LICENSE`) `[Verified]`|`50–160 ms` CPU `[Verified]`|Restricted to LiveKit Agents; heavier than Smart Turn v3.|
|**TurnGPT** ([arXiv:2010.10874](https://arxiv.org/abs/2010.10874))|GPT-2 small (`50,257` vocab) `[Verified]`|High on CPU `[Inferred]`|Superseded by Smart Turn v3.|
|**LiveKit Adaptive Interruption**|Acoustic onset classifier (`~200–300 ms`) `[Verified]`|Cloud GPU `[Verified]`|Cloud-only (`[Verified]`); falls back to VAD offline.|

### Barge-In Done Right: AEC3 + Sub-100 ms Interruption

1. **Fix AEC & gain staging:** Route both playback and capture through PipeWire `libpipewire-module-echo-cancel` (`aec/libspa-aec-webrtc` = WebRTC AEC3) at matched hardware rate (`48000 Hz`, `node.latency = "480/48000"` or `"1024/48000"`), downsampling once to `16 kHz`. Delete legacy `1.5×` TTS soft-clipping and `13×` software mic gain so linear echo cancellation stays calibrated. **SpeexDSP** uses ~half the CPU `[Estimate]` but fails under high speaker bleed, and raw **ALSA `asound.conf` plugins** lack system-wide reference sync.
2. **Sustained post-AEC trigger:** Require post-AEC `TEN VAD` speech sustained **`≥200 ms`** (`bargein_confirm_ms = 200`) to ignore coughs, backchannels, and servo clicks.
3. **Sub-100 ms TTS abort:** Replace sentence-blocking writes with a **20 ms PCM ring buffer** driven by a non-blocking audio callback. On `USER_BARGE_IN`, increment `session.turn_id`, cancel LLM HTTP/SSE and TTS synthesis tasks, and flush the ring buffer (`stream.abort()`), achieving **≤60–100 ms** stop latency `[Estimate]` while retaining the `200 ms+` pre-roll audio for `LISTENING`.

---

## 6. Deterministic Conversation State Machine

### Event-Driven Pure Core (Zero Thread Races)
- **Single-threaded reducer:** One `asyncio` loop owns `ConversationState`. Audio, vision, ASR, LLM, and TTS workers never mutate state—they push immutable `Event`s onto an `asyncio.Queue` and run `Effect` commands returned by `step(state, event, now_ms) -> (next_state, effects)`.
- **Epoch & Session Context:** `SessionContext` stores `{session_id, turn_id, anchor_embedding, pending_question, window_deadline_ms, presence}`. Every async effect carries `(session_id, turn_id)`; late completions from superseded turns drop in O(1).
- **Deterministic tests:** Injecting virtual monotonic `now_ms` replays simultaneous barge-in, stale LLM deltas, and group-room degradation in millisecond `pytest` runs.

### State Diagram

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> ATTENDING : WAKE_DETECTED or TAP_START
    ATTENDING --> LISTENING : AUDIO_READY
    ATTENDING --> IDLE : AUDIO_STALL or ABORT

    LISTENING --> THINKING : TURN_COMMITTED — addressee_ok
    LISTENING --> IDLE : NO_SPEECH_TIMEOUT or ADDRESSEE_REJECTED or ABORT

    THINKING --> SPEAKING : TTS_FIRST_FRAME — epoch_ok
    THINKING --> ATTENDING : WAKE_DETECTED
    THINKING --> IDLE : TURN_FAILED or TIMEOUT or ABORT

    SPEAKING --> LISTENING : USER_BARGE_IN — post_aec_vad>=200ms
    SPEAKING --> FOLLOW_UP : TTS_DONE — session_open
    SPEAKING --> IDLE : TTS_DONE — goodbye or ABORT

    FOLLOW_UP --> LISTENING : SPEECH_START — follow_up_allowed
    FOLLOW_UP --> ATTENDING : WAKE_DETECTED or TAP_START
    FOLLOW_UP --> IDLE : WINDOW_EXPIRED or ADDRESSEE_REJECTED or ABORT
```

### State / Event Transition Table

|State|Event|Guard|Next State|Timers & Side Effects|
|---|---|---|---|---|
|`IDLE`|`WAKE_DETECTED` / `TAP_START`|Audio stream `HEALTHY`|`ATTENDING`|New `session_id`, `turn_id += 1`; play 80 ms chime; snapshot 1.5 s pre-roll + `anchor_embedding`.|
|`ATTENDING`|`AUDIO_READY`|Chime/pre-roll ready|`LISTENING`|Start `no_speech_timeout (4000 ms)`, `max_turn (15 s)`, `TEN VAD`, `Moonshine`.|
|`LISTENING`|`VAD_SILENCE`|`≥200 ms` pause → `Smart Turn v3` (`<1800 ms` cap)|`THINKING` / `LISTENING` / `IDLE`|If EOT=true: run `AddresseeGate` (for follow-up turns, check `speaker_match` or `<1.2 s` + `pending_question <= 2.5 s`, `no_other_vocative`, `not(group && no_wake)`). Reject human-to-human chatter silently to `IDLE`.|
|`LISTENING`|`NO_SPEECH_TIMEOUT`|`now >= deadline` and no speech|`IDLE`|Stop ASR; clear session if first turn.|
|`THINKING`|`TTS_FIRST_FRAME`|`event.turn_id == current`|`SPEAKING`|Start 20 ms ring-buffer playback; enable post-AEC `bargein_vad`; cancel `15 s` thinking timeout.|
|`THINKING`|`TURN_FAILED` / `TIMEOUT`|Error or `15 s` elapsed|`IDLE`|Optional brief local failure cue or silent return.|
|`SPEAKING`|`USER_BARGE_IN`|Post-AEC `TEN VAD ≥200 ms`; `not(group && no_wake)`|`LISTENING`|`turn_id += 1`; emit `CancelLLM`, `CancelTTS`, `FlushRingBuffer (≤100 ms)`; seed `LISTENING` with pre-roll.|
|`SPEAKING`|`TTS_DONE`|`event.turn_id == current` and `not goodbye`|`FOLLOW_UP`|Set `window_deadline`: **`8000 ms`** (`pending_question`), **`6500 ms`** (default), **`0 ms`** (group without question).|
|`FOLLOW_UP`|`SPEECH_START`|`window_unexpired` and `follow_up_allowed`|`LISTENING`|Start `Moonshine` + `TEN VAD` tagged `source=follow_up` (preserving `anchor_embedding`).|
|`FOLLOW_UP`|`VISION_UPDATE` / `WINDOW_EXPIRED`|`faces >= 2 && facing_away` or `now >= deadline`|`IDLE`|Silently clear `anchor_embedding` and close session.|
|*Any active*|`AUDIO_STALL` / `ABORT`|Stream stall or stop|`IDLE`|`turn_id += 1`; flush LLM/TTS/ring buffer; trigger L1 audio reopen.|

### Presence & Multi-Person Degradation
- **1 face, facing TARS:** Full `FOLLOW_UP` (`6.5–8 s`); `"yes"`/`"no"` accepted within `2.5 s` of `pending_question`.
- **0 faces / camera disabled or stale (`>600 ms`):** Require `CAM++` speaker match + semantic continuation; reject ambiguous 1-word utterances unless answering `pending_question` within `2.5 s`.
- **≥2 faces (group room):** Collapse `FOLLOW_UP` (`window_deadline = 0`), requiring explicit `"Hey TARS"` or tap—unless `pending_question` is answered within `2.5 s` by the anchored speaker while facing TARS.

---

## 7. Do-Not-Build / Do-Not-Use List

1. **Do NOT open raw ALSA `hw:X,0`:** Always route through PipeWire's `echo_cancel_source`/`sink` so AEC3 has playback reference.
2. **Do NOT use RMS barge-in, `13×` software mic gain, or `1.5×` TTS clipping:** Distortion defeats linear AEC and latches on noise.
3. **Do NOT write whole TTS sentences to blocking streams:** Write ≤20 ms slices into an abortable ring buffer.
4. **Do NOT adopt TEN Framework, Moshi, RealtimeVoiceChat, Vocode, or LiveKit Cloud interruption:** Disqualified by license bans, GPU/VRAM demands, or cloud-coupled audio.
5. **Do NOT stream idle audio to cloud VAD or run always-on ASR name-spotting:** Leaks household talk and triggers on mentions.
6. **Do NOT mutate state from worker threads or wake on face sight alone.**

---

## 8. Open Questions & Unverified Items

1. **Pi 5 AEC3 CPU% (`[Verified]` gap):** No dependable public Pi 5 benchmark compares mono WebRTC AEC3 at `16 kHz` vs. `48 kHz` ([_partials-from-codex-run.md](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md#L9-L10)); benchmark CPU and thermals on-device.
2. **Concurrent ONNX budget:** Measure latency/thermals for **AEC3 + Zipformer KWS + TEN VAD + Smart Turn v3 + Moonshine Tiny + CAM++ + 5 Hz BlazeFace + PCA9685** under `OPENBLAS_NUM_THREADS=1`.
3. **Post-AEC3 noise accuracy:** Measure `Zipformer KWS` false-reject rate and `Moonshine Tiny` vs. `whisper.cpp tiny` WER against the `2482 Hz` room noise peak once AEC3 is active.
4. **CAM++ short-clip threshold:** Calibrate cosine threshold on `1.2–2.0 s` clips in reverberant rooms.
5. **Post-stop echo tail:** Measure residual echo in the first `100–250 ms` of playback onset to tune `bargein_confirm_ms`.
