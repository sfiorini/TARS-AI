# S3 evidence — turn-end detection & Whisper runtime benchmark (Spike 0a)

Measured on the robot (`tars`, `192.168.254.156`): Raspberry Pi 5 Model B Rev 1.1 (4× ARM Cortex-A76 @ 2.4 GHz, 8 GB RAM), Debian GNU/Linux 13 (trixie), Python 3.13.
Environment: `~/tars-spike/.venv` (`numpy 2.5.5`, `scipy 1.18.1`, `sherpa_onnx 2.0.4`, `onnxruntime 1.32.0`, `faster-whisper 1.2.1` / `ctranslate2 4.9.3`, `transformers 5.27.1`).
Post-suite thermal/clock check: `75.2 °C`, `vcgencmd get_throttled = 0xe0000` (historical flags 17–19 from earlier runs; current throttle bits 0–3 clear).

Reproducible scripts and saved raw JSON artifacts on `tars` under `~/tars-spike/`:
- `~/tars-spike/s3_turn_end.py` → `~/tars-spike/s3_turn_end_results.json`
- `~/tars-spike/s3_rss_latency.py` → `~/tars-spike/s3_rss_results.json`
- `~/tars-spike/s3_whisper_bench.py` → `~/tars-spike/s3_whisper_results.json`

---

## 1. Stimulus & audio audit (`session4/u_00.wav … u_29.wav`)

- **Corpus:** 30 owner utterances (Italian speaker reading English sentences with deliberate natural mid-sentence comma/dash pauses; `u_23.wav` = prompt 24 `"Stop."`), recorded via PipeWire `echo_cancel_source` at 48 kHz mono PCM16 (`8.533–8.544 s` per file), decimated 3:1 to 16 kHz float32 using anti-aliased `scipy.signal.resample_poly`. Prompts in `~/tars-spike/session4/prompts.txt`.
- **Pre-beep floor (`0.0–1.0 s`):** RMS `0.00039–0.00070` across 29 clips.
  - **Exception (`u_08.wav`):** `[0.0–1.0 s]` has RMS `0.04072` (peak `0.2358`, max Silero `0.461`, transcribed by Whisper as `"and warn me."`) — spillover across the 0.3 s inter-clip sleep from `u_07.wav`, whose speaker onset began late (`5.66 s`) and truncated mid-sentence at the `8.544 s` EOF (`"for the pasta"`).
- **Harness prompt `beep()` leak (`1.15–1.728 s`):** `session4.py` played `espeak-ng "beep"` into `echo_cancel_sink` at `t = 1.2 s`. Playback onset leaked past AEC up to peak `0.5003` (`u_16.wav`), triggering Silero VAD `p >= 0.5` in **24 / 30** clips (`32–224 ms` duration).
- **Scoring boundary & assertion:** All turn-end evaluations start at **`t = 1.728 s`** (`54 × 512 = 27,648` samples @ 16 kHz — exact 512-sample frame alignment with `t = 0`, strictly after every `beep()` onset leak and ≥320 ms before earliest owner speech onset at `2.08 s`). Asserted every clip (`30 / 30`) received scored voiced frames (minimum: `u_23.wav` `"Stop."` = 8 frames = `256 ms`).
- **Silent-drop trap observed:** Running `sherpa_onnx.VoiceActivityDetector` from `t = 0` with its default `min_speech_duration = 0.25 s` **silently dropped `u_23.wav` (`"Stop."`) completely (`[]`)** after the preceding `1.31–1.50 s` leaked beep shifted Silero LSTM state across the 8-frame threshold. Lowering `min_speech_duration = 0.10 s` (or masking `t < 1.728 s`) captures all `30 / 30` utterances.

---

## 2. Method & decision definitions

Models (both verified by SHA-256 against upstream releases in `~/tars-spike/models/`):
- **Silero VAD:** `silero_vad.onnx` (v4, `643,854 B`, SHA-256 `9e2449e1...`, MIT), 512-sample (`32 ms`) frames @ 16 kHz, `threshold = 0.5`.
- **Smart Turn v3.2:** `smart-turn-v3.2-cpu.onnx` (`pipecat-ai/smart-turn-v3`, `8,679,182 B`, SHA-256 `2bb02631...`, BSD-2-Clause), `ORT_SEQUENTIAL`, `intra_op_num_threads = 1` (design §3.2; also measured `intra_op = 2`), `inter_op_num_threads = 1`, `ORT_ENABLE_ALL`.
  - **Input fed:** 16 kHz mono audio from `max(1.728 s, t_first_voiced - 0.500 s)` up to decision timestamp `t_dec` (including trailing silence up to `t_dec`), truncated to trailing `8.0 s` (`128,000` samples) or **left-padded with leading zeros** to `8.0 s`; zero-mean unit-variance waveform normalization (`eps = 1e-7`), 80-mel Slaney log10 spectrogram (`n_fft = 400`, `hop = 160`, periodic Hann window), clamped `max - 8.0`, scaled `(x + 4) / 4` → `(1, 80, 800)` float32. Pure-NumPy feature extractor verified against `transformers.WhisperFeatureExtractor(chunk_length=8)` to max abs diff **`1.19e-7`** (identical sigmoid output: `0.972992` vs `0.972992`). Cut if `prob > 0.5`.

Two VAD gap grids were evaluated on the exact same `t >= 1.728 s` audio:
1. **Raw Silero frame rule (primary, exact ≥200 ms spec):** `prob >= 0.5` = voiced frame; ground truth end = end of last voiced frame `t_last_voiced`. Any gap `>= 7` consecutive non-voiced frames (`>= 224 ms >= 200 ms`) triggers an endpoint decision at `t_gap_start + 200 ms`. **Counts:** `15 / 30` utterances have `>= 1` mid-utterance gap (`17` total gaps; `u_16` and `u_20` have 2 each) + `30` true ends = `47` decision points. All 17 mid-utterance gaps have `608–3,360 ms` of voiced speech remaining (`>= 100 ms`).
2. **`sherpa_onnx.VoiceActivityDetector` (secondary, runtime VAD):** `threshold = 0.5, min_silence_duration = 0.20, min_speech_duration = 0.10, window_size = 512`. Internal Silero hysteresis (`threshold_off ~0.35`, requiring ~8 frames `< 0.35` = `~256 ms` to split, plus `88 ms` median / `240 ms` p95 tail overhang beyond raw `p >= 0.5`) yields `12 / 30` utterances with splits (`13` mid-utterance gaps) + `30` true ends = `43` decision points.

Smart Turn modes evaluated:
- **Single-shot (`+200 ms`):** Evaluated once at `t_gap_start + 200 ms` (and once at `t_last_voiced + 200 ms`). Without silence re-triggering, a `prob <= 0.5` hold at true end stalls until `EOT_CAP_TIMEOUT` (`15 s`).
- **`>=400 ms` silence re-trigger (design §4.2 / M2 plan §0a):** Evaluated at `+200, +600, +1000, ...` ms into any continuous silence (`<= gap_end` inside mid-utterance pauses; up to `15 s` from speech onset at true end, extending past `8.544 s` with verified quiet room-floor audio from `u_00 [0..1 s]`).

---

## 3. Turn-end results (`session4/u_00..u_29`)

### Summary comparison (isolated subprocess RSS/latency, `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MALLOC_ARENA_MAX=2`)

| Method (VAD grid) | Gap false-cut rate | All-decisions false-cut | Utts losing ending | False-hold @+200 ms | False-hold @+600 ms | False-hold @15 s cap | EoS→decision (med / p95) | Inference ms (med / p95) | Marginal RSS |
|---|---|---|---|---|---|---|---|---|---|
| **Pause rule 200 ms** (Raw Silero ≥224 ms) | **17 / 17 (100.0 %)** | 17 / 47 (36.2 %) | **15 / 30 (50.0 %)** | **0 / 30 (0.0 %)** | 0 / 30 | **0 / 30 (0.0 %)** | **224 / 224 ms** *(32 ms grid)* | 0.228 / 0.240 ms *(VAD)* | +13.0 MB *(133.6 MB)* |
| **Smart Turn v3.2 `+200 ms` single-shot** (Raw) | 10 / 17 (58.8 %) | 10 / 47 (21.3 %) | 10 / 30 (33.3 %) | **6 / 30 (20.0 %)** | — | **6 / 30 (20.0 %)** | 346 ms / **15 s cap** *(wait + inf)* | 146.0 / 146.4 ms *(1 th)* | +69.3 MB *(203.0 MB)* |
| **Smart Turn v3.2 `>=400 ms` re-trigger** (Raw) | **11 / 17 (64.7 %)** | 11 / 47 (23.4 %) | **11 / 30 (36.7 %)** | 6 / 30 (20.0 %) | **0 / 30 (0.0 %)** | **0 / 30 (0.0 %)** | **346 / 746 ms** *(200/600 + 146)* | 146.0 / 146.4 ms *(1 th)* | +69.3 MB *(203.0 MB)* |
| **Pause rule 200 ms** (`sherpa_onnx` VAD) | **13 / 13 (100.0 %)** | 13 / 43 (30.2 %) | **12 / 30 (40.0 %)** | **0 / 30 (0.0 %)** | 0 / 30 | **0 / 30 (0.0 %)** | **288.0 / 440.0 ms** *(max 515)* | ~0.23 ms *(VAD)* | 130.0 MB total |
| **Smart Turn v3.2 `+200 ms` single-shot** (`sherpa`) | 8 / 13 (61.5 %) | 8 / 43 (18.6 %) | 8 / 30 (26.7 %) | **2 / 30 (6.7 %)** | — | **2 / 30 (6.7 %)** | 434.0 ms / **15 s cap** | 146.0 / 146.4 ms *(1 th)* | +69.3 MB |
| **Smart Turn v3.2 `>=400 ms` re-trigger** (`sherpa`) | **8 / 13 (61.5 %)** | 8 / 43 (18.6 %) | **8 / 30 (26.7 %)** | 2 / 30 (6.7 %) | **2 / 30 (6.7 %)** | **0 / 30 (0.0 %)** | **434.0 / 958.5 ms** *(max 1234)* | 146.0 / 146.4 ms *(1 th)* | +69.3 MB |
| *Sensitivity: Pause rule 600 ms (Raw)* | *4 / 17 (23.5 %)* | *4 / 47 (8.5 %)* | *4 / 30 (13.3 %)* | *0 / 30 (0.0 %)* | *0 / 30* | *0 / 30 (0.0 %)* | *600 / 600 ms* | *0.228 / 0.240 ms* | *+13.0 MB* |

Notes on Smart Turn compute, threads, and sensitivity:
- **Compute breakdown (`intra_op = 1`):** `7.85 ms` NumPy log-mel + `138.17 ms` ORT = **`146.03 ms` median** (`146.35 ms` p95, `146.55 ms` max, `146.15 ms` CPU/call = **36.5 % of 1 core** during a 400 ms re-trigger burst). At `intra_op = 2`: `93.01 ms` median (`93.43 ms` p95) using `186.18 ms` CPU/call. Importing `transformers.WhisperFeatureExtractor` instead of NumPy adds `+10.0 ms` (`156.17 ms`) and `+16.6 MB` RSS (`219.59 MB`).
- **Baseline RSS:** Python + NumPy + SciPy + `onnxruntime` = `120.64 MB`; `+ Silero VAD` = `133.64 MB`; `+ Smart Turn v3.2` = `202.97 MB` (**+69.33 MB**).
- **Sensitivity checks (Raw Silero grid):** Removing `500 ms` pre-speech padding (`seg_start = first_voiced`) keeps mid-utterance cuts identical (`10 / 17`) and gives `5 / 30` true-end holds (`+200 ms`). Excluding EOF-truncated `u_07.wav` (`29` complete utterances, `16` gaps in `14` utts): Pause rule cuts `16 / 16` (`14 / 29` utts); Smart Turn `+200 ms` cuts `9 / 16` (`5 / 29 = 17.2 %` false-hold); Smart Turn re-trigger cuts `10 / 16` (`0 / 29` cap false-hold). All `6 / 6` `+200 ms` Raw holds resolve inside the recorded audio at `+600 ms`; under `sherpa_onnx` VAD, `u_11` (`0.0366` → `0.1553`) and `u_21` (`0.4705` → `0.5000`) resolve at **`+1000 ms`** (`0.6160` and `0.9256`, unpadded).
- **Pause-threshold sweep (Raw Silero):** `>=200 ms`: `17/17` (`15/30` utts); `>=400 ms`: `11/17` (`9/30` utts); `>=500 ms`: `10/17` (`8/30` utts); `>=600 ms`: `4/17` (`4/30` utts); `>=1000 ms`: `1/17` (`1/30` utts).

### Per-utterance breakdown (Raw Silero grid, `t >= 1.728 s`)

| File | Speech [on–end] (voiced) | Mid-utt gaps ≥224 ms (rem voiced) | Pause 200 ms | ST `@+200` (gap) | ST re-trig (gap) | True-end ST `@+200` / `@+600` (cut) | Utterance loses ending? (Pause / ST-retrig) |
|---|---|---|---|---|---|---|---|
| `u_00.wav` | 2.75–4.64 s (1856 ms) | — | OK | — | — | 0.975 / 0.986 (200) | No / No |
| `u_01.wav` | 2.30–7.39 s (4384 ms) | 4.992 s (384 ms, rem 1728 ms) | **FALSE CUT** | 0.114 HOLD | HOLD | 0.957 / 0.967 (200) | **Yes** / **No** |
| `u_02.wav` | 2.27–4.96 s (2688 ms) | — | OK | — | — | 0.873 / 0.973 (200) | No / No |
| `u_03.wav` | 2.43–5.95 s (3392 ms) | — | OK | — | — | 0.989 / 0.990 (200) | No / No |
| `u_04.wav` | 2.24–7.01 s (4608 ms) | — | OK | — | — | 0.943 / 0.966 (200) | No / No |
| `u_05.wav` | 2.69–6.98 s (4192 ms) | — | OK | — | — | 0.945 / 0.969 (200) | No / No |
| `u_06.wav` | 2.34–6.02 s (3680 ms) | — | OK | — | — | 0.980 / 0.983 (200) | No / No |
| `u_07.wav` | 5.66–8.54 s* (2432 ms) | 7.424 s (448 ms, rem 672 ms) | **FALSE CUT** | 0.980 CUT | **CUT** | **0.441** / 0.985 (600) | **Yes** / **Yes** |
| `u_08.wav` | 3.46–8.22 s (4544 ms) | 6.048 s (224 ms, rem 1952 ms) | **FALSE CUT** | 0.013 HOLD | HOLD | 0.911 / 0.976 (200) | **Yes** / **No** |
| `u_09.wav` | 2.11–6.69 s (4128 ms) | — | OK | — | — | 0.982 / 0.989 (200) | No / No |
| `u_10.wav` | 2.14–6.40 s (3488 ms) | 2.880 s (544 ms, rem 2752 ms) | **FALSE CUT** | 0.970 CUT | **CUT** | 0.967 / 0.949 (200) | **Yes** / **Yes** |
| `u_11.wav` | 2.08–5.82 s (1952 ms) | 2.944 s (1792 ms, rem 1088 ms) | **FALSE CUT** | 0.904 CUT | **CUT** | **0.038** / 0.616 (600) | **Yes** / **Yes** |
| `u_12.wav` | 2.14–5.79 s (3200 ms) | 3.232 s (224 ms, rem 2112 ms) | **FALSE CUT** | 0.679 CUT | **CUT** | 0.911 / 0.954 (200) | **Yes** / **Yes** |
| `u_13.wav` | 2.75–4.54 s (1792 ms) | — | OK | — | — | 0.961 / 0.988 (200) | No / No |
| `u_14.wav` | 2.66–5.22 s (1920 ms) | 3.680 s (640 ms, rem 896 ms) | **FALSE CUT** | 0.365 HOLD | **CUT** (@600) | **0.375** / 0.845 (600) | **Yes** / **Yes** |
| `u_15.wav` | 2.08–7.01 s (3968 ms) | 5.056 s (896 ms, rem 1056 ms) | **FALSE CUT** | 0.652 CUT | **CUT** | **0.330** / 0.869 (600) | **Yes** / **Yes** |
| `u_16.wav` | 2.21–7.36 s (3872 ms) | 2.720 s (640 ms); 5.952 s (512 ms) | **FALSE CUT** (×2) | 0.007; 0.712 | HOLD; **CUT** | 0.786 / 0.943 (200) | **Yes** / **Yes** |
| `u_17.wav` | 3.52–5.25 s (1696 ms) | — | OK | — | — | 0.931 / 0.980 (200) | No / No |
| `u_18.wav` | 2.37–4.99 s (2176 ms) | 3.008 s (320 ms, rem 1536 ms) | **FALSE CUT** | 0.956 CUT | **CUT** | 0.897 / 0.985 (200) | **Yes** / **Yes** |
| `u_19.wav` | 2.37–6.53 s (3808 ms) | 4.384 s (320 ms, rem 1792 ms) | **FALSE CUT** | 0.652 CUT | **CUT** | **0.272** / 0.845 (600) | **Yes** / **Yes** |
| `u_20.wav` | 2.59–6.78 s (3104 ms) | 4.480 s (544 ms); 5.152 s† (512 ms) | **FALSE CUT** (×2) | 0.015; 0.009 | HOLD; HOLD | 0.954 / 0.969 (200) | **Yes** / **No** |
| `u_21.wav` | 2.40–5.12 s (2496 ms) | 4.288 s (224 ms, rem 608 ms) | **FALSE CUT** | 0.890 CUT | **CUT** | **0.086** / 0.893 (600) | **Yes** / **Yes** |
| `u_22.wav` | 2.50–4.70 s (2080 ms) | — | OK | — | — | 0.967 / 0.976 (200) | No / No |
| `u_23.wav` | 2.82–3.07 s (256 ms) | — | OK | — | — | 0.983 / 0.986 (200) | No / No |
| `u_24.wav` | 2.94–5.38 s (2432 ms) | — | OK | — | — | 0.982 / 0.987 (200) | No / No |
| `u_25.wav` | 2.24–7.23 s (4480 ms) | 5.440 s (512 ms, rem 1280 ms) | **FALSE CUT** | 0.007 HOLD | HOLD | 0.954 / 0.984 (200) | **Yes** / **No** |
| `u_26.wav` | 2.72–4.74 s (2016 ms) | — | OK | — | — | 0.973 / 0.982 (200) | No / No |
| `u_27.wav` | 2.34–5.31 s (2944 ms) | — | OK | — | — | 0.975 / 0.982 (200) | No / No |
| `u_28.wav` | 2.11–3.97 s (1856 ms) | — | OK | — | — | 0.923 / 0.961 (200) | No / No |
| `u_29.wav` | 2.21–4.67 s (1888 ms) | 3.136 s (576 ms, rem 960 ms) | **FALSE CUT** | 0.969 CUT | **CUT** | 0.985 / 0.984 (200) | **Yes** / **Yes** |

*\*`u_07.wav` truncated mid-sentence at `8.544 s` EOF (`"for the pasta"`).*
*†In `u_20.wav`, the 4-frame segment `5.024–5.152 s` is a low-energy breath (`rms = 0.00139`, Whisper `"( ( ( ("`); `sherpa_onnx` VAD filters it into a single `1092 ms` pause (`ST = 0.0084` HOLD).*

---

## 4. Whisper vs `faster-whisper` benchmark (`session3/s_00..s_09`)

Measured on S1's exact 10 owner sentences (`session3/s_00.wav … s_09.wav`, 48 kHz → 16 kHz, ground truth `session3/sentences.txt`). All `faster-whisper` runs force full generator consumption (`list(segs)`). Every clip returned a non-empty transcript.
- `full` = `8.04 s` mean; `vad_post` = `sherpa_onnx` Silero VAD post-beep (`t >= 1.728 s`, `4.91 s` mean); `etrim` = amplitude `|x| > 0.01 ± 0.2 s` (`t >= 2.0 s`, `4.32 s` mean).
- **Audited WER** normalizes two reference spelling/numeral mismatches present in `sentences.txt` (`colour` → `color` in `s_03`; `twelve` → `12` in `s_07`).

| Engine (int8) | Input | Threads | Beam / TS | Median ms | p95 ms | Mean WER (strict) | Med WER | Audited WER | Process RSS / HWM |
|---|---|---|---|---|---|---|---|---|---|
| **`sherpa-onnx` `base.en`** | `vad_post` (4.91 s) | **2** | greedy | **1279.0** | 1444.5 | **6.4 %** | 0.0 % | 5.7 % | 453.2 / 453.2 MB |
| `sherpa-onnx` `base.en` | `vad_post` (4.91 s) | **1** *(§3.2)* | greedy | 1734.6 | 1933.9 | 6.4 % | 0.0 % | 5.7 % | 453.0 / 453.0 MB |
| `sherpa-onnx` `base.en` | `etrim` (4.32 s) | 2 | greedy | 1236.4 | 1325.6 | 6.4 % | 0.0 % | 5.7 % | — |
| `sherpa-onnx` `base.en` | `full` (8.04 s) | 2 | greedy | 1468.7 | 1610.0 | 6.4 % | 0.0 % | 4.9 % | — |
| `faster-whisper` `base.en` | `vad_post` (4.91 s) | **2** | `b=1, no_ts` | **1751.0** | 1772.5 | 6.1 % | 3.6 % | 5.4 % | 312.7 / 383.3 MB |
| `faster-whisper` `base.en` | `vad_post` (4.91 s) | 2 | `b=1, ts` | 1787.7 | 1827.5 | 6.1 % | 3.6 % | 5.4 % | — |
| `faster-whisper` `base.en` | `vad_post` (4.91 s) | 2 | `b=5, ts` *(default)* | 1893.6 | 1972.1 | 6.1 % | 3.6 % | 5.4 % | — |
| `faster-whisper` `base.en` | `vad_post` (4.91 s) | **1** | `b=1, no_ts` | 2701.3 | 2750.6 | 6.1 % | 3.6 % | 5.4 % | 261.8 / 383.7 MB |
| `faster-whisper` `base.en` | `vad_post` (4.91 s) | 4 | `b=1, no_ts` | 1881.0 | 1941.2 | 6.1 % | 3.6 % | 5.4 % | — |
| `faster-whisper` `base.en` | `full` (8.04 s) | 2 | `b=1, no_ts` | 1812.7 | 1879.8 | 5.3 % | 0.0 % | 4.6 % | — |
| **`sherpa-onnx` `tiny.en`** | `vad_post` (4.91 s) | **2** | greedy | **667.0** | 739.9 | **18.4 %** | 8.4 % | 17.0 % | 337.9 / 337.9 MB |
| `sherpa-onnx` `tiny.en` | `vad_post` (4.91 s) | 1 | greedy | 916.8 | 1014.0 | 18.4 % | 8.4 % | 17.0 % | 339.3 / 339.3 MB |
| `sherpa-onnx` `tiny.en` | `etrim` (4.32 s) | 2 | greedy | 646.8 | 700.3 | 8.3 % | 7.1 % | 6.9 % | — |
| `sherpa-onnx` `tiny.en` | `full` (8.04 s) | 2 | greedy | 788.4 | 844.5 | 14.5 % | 3.6 % | 13.1 % | — |
| `faster-whisper` `tiny.en` | `vad_post` (4.91 s) | 2 | `b=1, no_ts` | 920.3 | 954.9 | 12.9 % | 7.4 % | 12.2 % | 255.1 / 296.1 MB |
| `faster-whisper` `tiny.en` | `vad_post` (4.91 s) | 1 | `b=1, no_ts` | 1354.4 | 1391.3 | 12.9 % | 7.4 % | 12.2 % | 247.5 / 296.1 MB |
| `faster-whisper` `tiny.en` | `vad_post` (4.91 s) | 2 | `b=5, ts` | 1028.6 | 1080.1 | 10.2 % | 3.6 % | 9.5 % | — |

**Findings:**
- `faster-whisper` (`CTranslate2`) is installable cleanly on Debian trixie ARM64 (`1.2.1` + `ctranslate2 4.9.3`), uses lower peak RSS (`383 MB` vs `453 MB` for `base.en`), and matches `base.en` WER (`6.1 %` vs `6.4 %`), **but is 37–56 % slower than `sherpa-onnx`** (`1751 ms` vs `1279 ms` at 2 threads greedy; `2701 ms` vs `1735 ms` at 1 thread) because ONNX Runtime exploits Cortex-A76 NEON/dot-product int8 kernels better than CTranslate2.
- `sherpa-onnx` `base.en` int8 (`vad_post`, `num_threads=2`) stays the default STT. Note that if `tars-audio` enforces `intra-op = 1` strictly (design §3.2), `sherpa-onnx base.en` latency rises from `1279 ms` (`2` threads) to **`1735 ms`** median (`1934 ms` p95).

---

## 5. Decision (against the M2 plan 0a rule)

**Decision: Ship the Pause Rule as the default `EndpointProvider`; keep Smart Turn v3 (`smart-turn-v3.2-cpu.onnx`) registered behind the same `EndpointProvider` interface (non-default).**

Justification against the rule (*"Smart Turn is the default endpoint provider only if it cuts measurably less than the pause rule at equal-or-better false-hold"*):
1. **Fails equal-or-better false-hold at matched decision latency (`+200 ms`):** Single-shot Smart Turn false-holds **`20.0 %` (6 / 30)** on the Raw Silero grid and **`6.7 %` (2 / 30)** on `sherpa_onnx` VAD (all stalling to the `15 s` cap without re-trigger) vs **`0.0 %`** for the Pause Rule.
2. **Re-trigger fixes cap false-holds only with large latency/RAM/CPU cost and weak cut reduction:** With `≥400 ms` silence re-trigger, Smart Turn still fails on **`61.5–64.7 %`** of mid-sentence pauses (`8 / 13` on `sherpa_onnx`, `11 / 17` on Raw Silero), rescuing only **4 / 30** utterances (`15 → 11` Raw; `12 → 8` `sherpa_onnx`), because grammatically valid pre-comma clauses (`"Hey TARS,"`, `"Wait, hold on —"`, `"Tell me a joke,"`, `"Okay, thank you —"`, `"Play some jazz,"`, `"Set a timer for twelve minutes"`) score `0.65–0.98` complete, and longer re-trigger windows flip holds into cuts (`u_14` `640 ms` pause). Achieving `0 %` cap false-hold pushes end-of-speech→decision `p95` from `224 ms` (`440.0 ms` on `sherpa_onnx`) to **`746–958.5 ms`** (`max 1234 ms`), adds **+69.3 MB RSS**, and burns **146 ms / check** (`36.5 %` of 1 core during silence polling).
3. **Configurability beats ML overhead here:** Raising the Pause Rule's `min_silence_duration` to e.g. `500–600 ms` in config cuts only **`23.5 %` (`4 / 17`, `4 / 30` utts)** at `600 ms` with `0 %` false-hold, lower `p95` latency (`600 ms` vs `746–958.5 ms`), and `0 MB` / `0 ms` extra cost. Keeping Smart Turn v3 registered behind `EndpointProvider` preserves zero-cost opt-in.

---

## CORRECTIONS — earlier claims invalidated or refined by S3

1. **Smart Turn v3 RAM and latency (`R1` / design §5.3):** Earlier documents cited **`8 MB` RAM** and projected **`~30–80 ms`** Pi 5 latency (from `~12 ms` server / `~50–60 ms` CPU blog figures). **Measured on Pi 5:** **`146.03 ms` median (`146.35 ms` p95)** at `intra_op = 1` (`93.01 ms` at `intra_op = 2`), and **+69.33 MB marginal RSS** (`+85.95 MB` if importing `transformers`), not `8 MB` (which is only the `.onnx` file size on disk).
2. **`S1-evidence.md` Whisper WER (`4 %` `base.en`, `9 %` `tiny.en`) and "VAD trimming improves WER by 2 pp":**
   - **Verified:** `sherpa-onnx base.en` latency (`1468.7 ms` full vs S1 `1500 ms`; `1279.0 ms` Silero-VAD-trimmed / `1236.4 ms` energy-trimmed vs S1 `1233 ms`), `tiny.en` latency (`788.4 / 667.0 / 646.8 ms` vs S1 `810 / 650 ms`), and full-clip WER (`6.4 %` `base.en` vs S1 `6 %`; `14.5 %` `tiny.en` vs S1 `15 %`).
   - **Corrected:** Under Silero VAD trimming (`min_silence = 0.20, min_speech = 0.10`), `base.en` WER stayed **`6.4 %` strict / `5.7 %` audited-ref** (median `0.0 %`, never `4 %`), and `tiny.en` **worsened from `14.5 %` (full) to `18.4 %`** because tight VAD boundaries clipped initial consonants (`"How"` → `"Many"`, `"Play"` → `"Blay"`). Energy trimming (`|x| > 0.01 ± 0.2 s`) reproduced S1's `tiny.en` **`8.3 %`** (~`9 %`) while `base.en` stayed `6.4 %` (`5.7 %` audited). Also, `2 / 10` `session3` clips (`s_03`, `s_05`) trigger Silero VAD on the `1.3 s` `beep()` leak if not masked before `1.728 s`.
3. **`sherpa_onnx` VAD `min_speech_duration = 0.25` silent-drop risk:** With default `min_speech_duration = 0.25`, `sherpa_onnx.VoiceActivityDetector` silently dropped `u_23.wav` (`"Stop."`) when run from `t = 0`, and `24 / 30` `session4` clips triggered Silero `p >= 0.5` on the `1.3–1.6 s` AEC playback-onset `beep` leak. M2's `tars-audio` must set `min_speech_duration <= 0.10` and ignore/discard `ATTENDING` ack-onset capture before `LISTENING` opens.
