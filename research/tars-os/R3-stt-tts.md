# R3: STT/TTS on Pi 5 + the TARS Voice (condensed from the Hydrogen run)

Full text lives in the research thread; this file keeps the decision-grade facts. Tags: `[v]` verified by the researcher, `[i]` inferred.

## 1. The Italian trap (decisive)

These do **NOT** support Italian: SenseVoice-Small, Paraformer, Distil-Whisper, **Parakeet-TDT-0.6B-v2**, **Moonshine (all versions)**, MeloTTS `[v]`. The predecessor's config advertised Italian with a SenseVoice default — exactly the defect the owner suspects.

STT options that DO cover both English and Italian:

| Engine | Disk | RAM | Pi5 speed | EN/IT WER | Stream | License |
|---|---|---|---|---|---|---|
| **Parakeet-TDT-0.6B-v3** (sherpa-onnx int8) | 639 MB | **~1.5–2.0 GB** | ~0.21 RTF | LS 1.93%; **FLEURS-IT 3.00%** | no (VAD batch) | CC-BY-4.0 / Apache-2.0 |
| whisper.cpp tiny/base q8_0 | 41.5 / 78 MB | 273 / 388 MB | 0.10–0.45 RTF | weak (tiny IT poor) | batch | MIT |
| whisper.cpp small q8_0 | 252 MB | 852 MB | 0.8–1.2 RTF | LS 3.4% | batch | MIT |
| sherpa Zipformer EN | 69 MB | ~200 MB | 0.05–0.15 RTF | LS 2.35% | **yes** | Apache-2.0 — **EN only** |
| Moonshine Tiny streaming | 35 MB | 150–250 MB | **237 ms** [v] | avg 12% | **yes** | MIT — **EN only** |
| Kroko Community | 148 MB/lang | ~250 MB | 0.08–0.20 RTF | EU | yes | **CC-BY-SA** |
| Vosk small (en/it packs) | 40/48 MB | ~120 MB | 0.10–0.25 RTF | IT CV 16.88% | yes | Apache-2.0 |

**Recommendation:** Parakeet-v3 through `sherpa-onnx` for the multilingual path (auto language ID + punctuation), with whisper.cpp tiny/base as the low-RAM fallback. English-only fast path: Moonshine Tiny streaming (237 ms finalization) — but it cannot be the default if Italian matters.

**RAM conflict to resolve:** Parakeet at 1.5–2.0 GB does not coexist comfortably with AEC + KWS + VAD + TTS + display + a 0.6B local LLM inside 8 GB. This makes the local LLM and Parakeet mutually exclusive candidates.

## 2. TTS

| Engine | Disk | RAM | Pi5 RTF | License | Stream | IT |
|---|---|---|---|---|---|---|
| **Piper (`piper1-gpl`)** en_US-joe-med, it_IT-paola-med | 60.3 MB/voice | ~120 MB | **0.12–0.14** [v] | **engine GPL-3.0** (espeak-ng); `joe` voice CC0 | per-sentence | yes |
| **Kokoro-82M (`kokoro-pi` int8)** | 82–109 MB | ~350 MB | **0.51** (raw ONNX 1.04–1.54) | weights **Apache-2.0**; wrapper MIT; **espeak GPL-3.0** | clause | yes (`im_nicola`, `if_sara`) |
| Kitten TTS 2 nano/mini | 17 / 83 MB | 50–250 MB | <0.5 [i] | Apache-2.0 | sentence | yes (mini) |
| Kyutai Pocket TTS | 100M | ~500 MB | 0.7–1.2 [i] | MIT code, CC-BY-4.0 weights (gated) | audio frame | yes |
| Supertonic 3 | 380 MB | 600 MB | 0.2–0.5 [i] | MIT / **OpenRAIL-M**, archived | sentence | yes |
| MeloTTS | ~100M | 500 MB | 0.5–1.0 [i] | MIT | sentence | **no IT** |
| Coqui XTTS-v2 | 1.8 GB | 3–4 GB | 10–20× [i] | **CPML non-commercial** | GPU | yes — **forbidden by D5** |
| Orpheus-3B / Dia-1.6B / CSM-1B / Kyutai 1.6B / Chatterbox | ≥350 MB–3.5 GB | 2.5–10 GB | >>1.0 | mixed | LLM-decode | GPU targets |

**Recommendation:** Piper (`en_US-joe-medium` + `it_IT-paola-medium`) — 0.12–0.14 RTF leaves >85 % CPU. Kokoro as the quality option at ~4× the CPU.

## 3. ⚠ Licensing contradiction with the design doc

The design's §16 listed "Piper code — MIT/Apache-2.0 — ship". **That is wrong.** The maintained Piper is `piper1-gpl` (GPL-3.0) because phonemization runs through `espeak-ng` (GPL-3.0). Kokoro hits the same wall: weights are Apache-2.0 but its G2P is espeak.

Under **D5 (permissive only, commercial door open)**, GPL-3.0 is not permissive. Three honest options:
1. Keep GPL components behind a **process boundary** (separate executable, pipe/memfd) — the standard mitigation, but legally a judgement call, not a certainty.
2. Use the **last MIT-licensed Piper** snapshot (older, less maintained) with a non-espeak G2P.
3. Accept GPL-3.0 for the TTS component only, keeping the robot core Apache-2.0 — fine unless the owner ever ships a closed product.

**This needs an owner decision.** It is not a detail: it decides which TTS ships and what the repo licence means in practice.

## 4. First-audio-out (measured chain, Piper default)

| Stage | Time |
|---|---|
| VAD + Smart Turn v3.2 trigger | 240 ms [v] |
| STT decode (Moonshine Small / Parakeet-v3) | 527–630 ms |
| cloud LLM TTFT to first 8–12 word clause | ~300 ms [i] |
| clause-1 synthesis (Piper 2.5 s × 0.13) | 325 ms [v] |
| in-process DSP + ring/period | 50 ms |
| **TTS-only TTFA** | **~375 ms** |
| **Full turn TTFA (speech end → speaker)** | **~1.44–1.55 s** |

So the design's "750–1350 ms" was optimistic; **~1.5 s is the honest number** for local STT → cloud LLM → local TTS. Cloud TTS WS (Fish ~120–180 ms) shortens the last stage only.

## 5. TARS voice DSP chain (concrete, replaces the old chorus+overdrive)

`rubberband=pitch=0.9439:formant=preserved, highpass=f=180, equalizer=f=420:width_type=q:width=1.2:g=-3.0, equalizer=f=2400:width_type=q:width=1.4:g=3.5, lowpass=f=4800, aeval='0.85*val(0)+0.15*val(0)*sin(2*PI*32*t)', acompressor=threshold=-20dB:ratio=4:attack=5:release=60:makeup=3dB, asoftclip=type=tanh:param=1.5, alimiter=limit=0.841:attack=2:release=40`

- −1 semitone (`0.9439`), formant preserved; band 180 Hz–4.8 kHz; −3 dB @ 420 Hz; +3.5 dB @ 2.4 kHz; **32 Hz ring-mod at 15 % wet** (100 % wrecks intelligibility); 4:1 compression; `tanh(1.5)` grit; **target −16.0 LUFS / −1.5 dBTP**.
- Run in-process (`scipy.signal.sosfilt` + `np.tanh` + `pedalboard.PitchShift`) or one persistent FFmpeg pipe — never a fork per chunk.
- Custom Piper voice training: 15–30 min of 22.05 kHz WAV, ~2–6 h on one rented T4/L4 (~$1–5). Cloud cloning costs per character and carries IP risk on a film voice. **Cheapest reproducible: stock CC0 `joe` + versioned `tars_dsp.toml`.**

## 6. Cancellation, per engine

- In-process ONNX (Piper/Kokoro/Kitten): `session.run()` is unpreemptible — cap clause 1 at ≤12 words (~325 ms tail), check a `cancel_gen` counter before *and* after inference, drop the output.
- Subprocess (ffmpeg/CLI): `terminate()`, then `SIGKILL` after 50 ms, close pipes.
- Cloud WS: send stop/EOS and close the socket immediately.
- Sink: atomically zero the ring and call `out_stream.abort()` — **never `.stop()`**, which drains 0.5–2 s (this is exactly the predecessor's 2–3 s barge-in tail).

## 7. Audio out

**The Pi 5 has no 3.5 mm jack** (HDMI/BT only) — so "USB speaker" in D1 is the only option today, which is fine and consistent. If audio ever moves to I2S: `MAX98357A` (`dtoverlay=max98357a,no-sdmode`), `PCM5102A` (`hifiberry-dac`), HiFiBerry DAC+/DAC2 HD, Pi DAC+. Avoid `Waveshare WM8960` (RP1 I2S clock issues). Give the USB DAC its own 5 V rail — servo brownouts wedge PipeWire USB ALSA (`-9985`).

## 8. Word timestamps (for gesture sync)

Available: Deepgram/AssemblyAI JSON words, `sherpa-onnx` Zipformer/Kroko/Parakeet (`result.tokens` + float `result.timestamps`, merge BPE `▁`), Vosk `SetWords(true)`. `whisper.cpp`/`faster-whisper` only via DTW (costly). **Moonshine returns none** — VAD segmenter only. This decides the §8.5 gesture-sync fallback: prefer sherpa-onnx (tokens+timestamps) over Moonshine if sample-accurate gesture timing matters more than 237 ms finalization.

## 9. Cloud providers (for the failover state machine)

Fish Audio `POST /v1/tts` + `wss://api.fish.audio/v1/tts/live`, `$15/1M UTF-8 bytes`, **402 on zero credit**. ElevenLabs stream + `stream-input` WS, ~$0.04–0.08/1k chars, **429/401 with "quota" body — not 402**. Deepgram nova-3 WS (EN+IT+words, ~$0.005/min), AssemblyAI universal streaming (32 langs incl IT, words + EOT), OpenAI `gpt-4o-mini-transcribe` (strong EN/IT code-switch), DeepInfra whisper-large-v3-turbo (cheapest batch).
Failover: only swap **before** the first emitted chunk (never splice voices mid-utterance). quota/auth → 0 retries, open circuit 1800 s, fall to local. rate-limit/transient → 1 retry at 1.0 s, then open 60 s, half-open probe.
