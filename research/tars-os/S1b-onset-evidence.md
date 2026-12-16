# S1b / Spike 0b evidence — AEC onset with real Piper + DSP speech

Measured on the robot (`tars`, `192.168.254.156`): Raspberry Pi 5, Debian 13, kernel
`6.18.65+rpt-rpi-2712`, PipeWire 1.4.2. Capture run 2026-12-14 13:34–13:38 local robot time
(−06:00), temperature **65.9 °C before → 63.1 °C after**, `vcgencmd get_throttled = 0xe0000`
before and after (historical bits 17–19 only; current-state bits clear — not a new fault).
AEC graph verified before capture: `echo_cancel_capture ← alsa_input…capture_FL`,
`echo_cancel_playback → alsa_output…playback_FL`, defaults `echo_cancel_sink`/`echo_cancel_source`,
both at volume 1.00 (`wpctl`). Room floor: in-clip pre-onset (500 ms before aligned onset)
RMS median **0.00113 (−58.9 dBFS)**; a dedicated 6 s no-playback capture measured RMS 0.00368 /
peak 0.032 over the whole file (first ~1 s decayed from 0.0088 to ~0.0013 100 ms bins — a
`pw-record` startup transient), with **no** 100 ms bin above 0.01. No claim of silence anywhere
below is unmeasured.

Scripts and raw data on the robot under `~/tars-spike/`:
`s1b_synth.sh`, `s1b_loudness.py`, `s1b_capture.py`, `s1b_analyze.py`, `s1b_burst_diag.py`;
data in `~/tars-spike/s1b/` (`texts.txt`, `raw/`, `dsp/`, `play/`, `capture/`,
`loudness.json`, `s1b_results.json`, `burst_diag.json`, `capture_timing.json`,
`dsp_filtergraph.txt`, `probe.wav`, calibration captures `capture/probe_*.wav`).

## Gate result (M2 plan §0b)

**FAIL.** Post-AEC Silero VAD reached ≥200 ms sustained `p ≥ 0.5` during playback in
**5 / 30 clips (06, 13, 19, 21, 23)**, longest run **14 frames = 448 ms**. The gate required
no self-interrupt on any of 30 clips. Per the plan: **barge-in ships off, and the ≤400 ms
onset→silence criterion is reported as not met.** Two further clips (10, 11) reached 6 frames
= 192 ms — one frame short of the criterion.

## 1. Piper install and voice

- Package installed in an isolated venv `~/tars-tts-spike/.venv` (not the spike venv):
  **`piper-tts 1.9.1`** (`piper_tts-1.9.1-cp39-abi3-manylinux_2_17_aarch64…whl`),
  project `github.com/OHF-voice/piper1-gpl`, **licence GPL-3.0-or-later** (`pip show piper-tts`).
  `piper1-gpl` is not a PyPI distribution name (404 on PyPI; `pip install piper1-gpl` finds no
  versions) — the PyPI distribution for the piper1-gpl project is `piper-tts`. Dependencies
  installed with it: `onnxruntime 1.32.0`, `pathvalidate 3.3.1`, `numpy 2.5.5`, `protobuf 7.37.0`.
  Entry point used: `~/tars-tts-spike/.venv/bin/piper` (the `python -m piper` form collides
  with piper's own `-m MODEL` flag).
- Voice: **`en_US-joe-medium`** from `rhasspy/piper-voices`
  (`en/en_US/joe/medium/en_US-joe-medium.onnx`, 63,221,984 bytes,
  MD5 `8dd388e2a102cbde27ca3fba4e78f488` — matches `voices.json`; SHA-256
  `abf4b998e34045cbd00eaf050de2de620f81ded6eb8b85a24b022a1c2b3f08d2`).
  **Voice licence: CC0** (dataset licence per the voice `MODEL_CARD`: dataset
  `OHF-Voice/voice-datasets`, CC0; base model also CC0). No NC terms. This is the stock voice
  the design §6.2/R3 nominate (`joe` + versioned DSP) — deliberately *not* the custom
  `TARS.onnx` found on the robot, whose dataset licence is undocumented.

## 2. DSP chain actually used

`rubberband` **is present** in this ffmpeg build (`ffmpeg 7.1.5-0+deb13u1+rpt2`, filter list
includes `rubberband … formant=preserved`), so no substitute was needed and nothing was dropped.
The design §6.2 graph was applied verbatim (plus a final `aresample=48000` so playback and
capture share 48 kHz):

```
rubberband=pitch=0.9439:formant=preserved, highpass=f=180,
equalizer=f=420:width_type=q:width=1.2:g=-3.0,
equalizer=f=2400:width_type=q:width=1.4:g=3.5, lowpass=f=4800,
aeval='0.85*val(0)+0.15*val(0)*sin(2*PI*32*t)',
acompressor=threshold=-20dB:ratio=4:attack=5:release=60:makeup=3dB,
asoftclip=type=tanh:param=1.5, alimiter=limit=0.841:attack=2:release=40,
aresample=48000
```

Input chain: Piper (`en_US-joe-medium`, 22 050 Hz out, default settings) → above graph →
48 kHz mono s16 playback files. Raw Piper output peaks at 1.000; after DSP, per-clip true peak
−1.39…−3.25 dBTP, RMS 0.077–0.108.

## 3. Loudness: the raw chain does not hit −16 LUFS

Measured per clip with `ffmpeg loudnorm=I=-16:TP=-1.5:print_format=json` (`input_i`/`input_tp`)
on the raw DSP output (`s1b_loudness.py` → `loudness.json`):

| | Integrated (LUFS) | True peak (dBTP) |
|---|---|---|
| Raw DSP chain, 30 clips | median **−20.1**, range −21.3…−18.2 | −3.3…−1.4 |
| Needed gain to reach −16.0 LUFS | **+2.2…+5.3 dB** (median ≈ +4.1 dB) | — |

Playback gain was capped at ≤ 1.0 (0 dB, no boosting) per the brief, so **no clip was boosted**:
28/30 played at 0 dB gain, and clips 24/26 were trimmed −0.11/−0.01 dB so their true peak
meets −1.5 dBTP. Playback therefore ran **2.2–5.3 dB below the −16 LUFS target** — the
measurements below are at the level the un-boosted chain actually produces, which is the
conservative direction for an echo-leak gate only in level, not in conclusion (see §7).

## 4. Stimulus and capture

30 texts (`~/tars-spike/s1b/texts.txt`): **23 multi-clause TARS-like replies** (file durations
4.75–6.98 s; four files exceed 6 s — 03: 6.39, 06: 6.98, 07: 6.20, 13: 6.90 — disclosed, Piper's
rate on these texts, not trimmed) and **7 short acks** ("Yes?" ×3, "Go ahead." ×4, file durations
0.87–1.13 s). Piper files carry ~230–255 ms of leading near-silence before the first sample
above 0.001 (measured per clip; "voiced" durations in `s1b_results.json`).

Per clip: `pw-record --target echo_cancel_source --rate 48000 --channels 1 --format s16`,
sleep 1.5 s, `pw-play --target echo_cancel_sink <playback.wav>` (blocking), sleep 1.0 s tail,
SIGINT `pw-record`; 1.0 s gap between clips. The first 200 ms after playback start is therefore
inside the capture by construction. A 6 s no-playback room-floor capture preceded the run.

## 5. Method (exact definitions)

**Alignment.** Per clip, the playback file was aligned into the capture by normalised
cross-correlation of the **first 400 ms of voiced playback** (template = playback samples from
its first |x| > 0.001 sample) against the capture, searching file-lag ∈ [1.40, 1.80] s.
That window is probe-calibrated: a known-burst probe file (bursts at 0.25/1.25/2.25 s) played
through the identical spawn pattern gave whole-file xcorr lags of 1.544, 1.609, 1.612, 1.609,
1.608 s (trials 1–4 within 4 ms; trial 0, the first after the main run, 65 ms early).
Per-clip lag400 range was 1.461–1.781 s (median 1.592 s), correlation coefficient median 0.114
(range 0.040–0.240 — low, because steady-state residual is largely suppressed; the onset
template is where leak is strongest). A 200 ms-template estimate agreed within 10 ms on 24/30
clips; clips **07 (168 ms), 17 (193 ms) and 11 (63 ms)** disagree by >50 ms and are flagged `*`
in the table — their onset-window RMS values carry that alignment uncertainty. The VAD gate
does not depend on it: the longest ≥0.5 run over the **whole capture file** is identical to the
onset-window run for every clip.

**Onset** `t_onset` = aligned capture position of the playback's first |x| > 0.001 sample
(i.e. first voiced sample — file-leading silence does not excite the AEC and is excluded;
leading silence per clip is in the JSON). Windows are cumulative from `t_onset`:
onset50/100/200/400 = `[t_onset, t_onset+W)`. **Steady** = `[t_onset+500 ms, last voiced
playback sample)` (last |x| > 0.001 in the play file, aligned); undefined (`—`) for clips
00/09/27 whose voiced duration is <500 ms. Playback reference RMS uses the identical play-file
ranges; reduction dB = 20·log₁₀(resid RMS / play RMS).

**VAD.** Raw Silero (`~/tars-spike/models/silero_vad.onnx`, same model/SHA as S3), 512-sample
frames at 16 kHz (capture decimated 3:1 with `scipy.signal.resample_poly`, as S3), run
continuously from capture sample 0, threshold 0.5 — the S3 `run_raw_silero` code verbatim.
Scored on frames starting in `[t_onset, t_playfile_end)` (everything after playback start is
included; nothing is excluded). Longest run = consecutive frames with p ≥ 0.5; run ms =
frames × 32. **Self-interrupt ⇔ longest run ≥ 7 frames (224 ms ≥ the 200 ms criterion).**

**Owner-speech reference** (recomputed from `session4/u_00…29.wav` on the robot, same Silero
run, frames ≥1.728 s as S3): RMS over voiced-frame samples only = **0.0286–0.0547, median 0.0383**;
peak (16 kHz) 0.169–0.387. The brief's quoted range (RMS ~0.015–0.041, peak 0.17–0.50) is
definition-dependent (span/whole-file RMS is lower); margins below are given against both the
recomputed median (0.0383) and the quoted low end (0.015, conservative).

## 6. Per-clip results

Residual levels are post-AEC capture RMS in **dBFS** over the stated window. `S` = short ack,
`L` = long reply. Full RMS values, playback RMS, reductions, lags/coefficients, loudness and
per-frame VAD probabilities are in `s1b_results.json`. `*` = lag estimators disagree >50 ms
(onset RMS uncertain; gate unaffected — see §5).

| Clip | Kind | onset50 | onset100 | onset200 | onset400 | steady | VAD max p | Longest run | Self-int |
|---|---|---|---|---|---|---|---|---|---|
| 00 | S | −60.5 | −62.8 | −64.4 | −63.7 | — | 0.05 | 0 f (0 ms) | no |
| 01 | S | −67.9 | −68.0 | −67.6 | −66.3 | −61.0 | 0.04 | 0 f (0 ms) | no |
| 02 | L | −50.8 | −53.4 | −56.2 | −58.5 | −43.6 | 0.83 | 2 f (64 ms) | no |
| 03 | L | −57.1 | −57.8 | −48.4 | −51.3 | −44.0 | 0.84 | 3 f (96 ms) | no |
| 04 | L | −42.8 | −33.0 | −36.0 | −39.0 | −39.8 | 0.75 | 3 f (96 ms) | no |
| 05 | L | −57.8 | −58.0 | −38.9 | −35.2 | −23.8 | 0.88 | 3 f (96 ms) | no |
| 06 | L | −31.3 | −34.2 | −29.9 | −18.9 | −24.8 | 0.99 | **14 f (448 ms)** | **YES** |
| 07* | L | −58.2 | −58.8 | −59.4 | −43.6 | −27.4 | 0.86 | 3 f (96 ms) | no |
| 08 | L | −28.8 | −25.1 | −28.1 | −31.1 | −36.7 | 0.96 | 3 f (96 ms) | no |
| 09 | S | −61.3 | −60.5 | −51.3 | −53.5 | — | 0.44 | 0 f (0 ms) | no |
| 10 | L | −60.7 | −61.0 | −60.1 | −58.8 | −37.3 | 0.97 | 6 f (192 ms) | no |
| 11* | L | −60.7 | −55.8 | −57.9 | −59.3 | −36.5 | 0.98 | 6 f (192 ms) | no |
| 12 | S | −56.9 | −57.7 | −51.3 | −32.9 | −60.6 | 0.86 | 2 f (64 ms) | no |
| 13 | L | −58.6 | −59.6 | −60.2 | −60.0 | −46.3 | 0.90 | **14 f (448 ms)** | **YES** |
| 14 | L | −47.2 | −33.3 | −36.2 | −39.2 | −39.6 | 0.85 | 2 f (64 ms) | no |
| 15 | L | −60.6 | −58.9 | −59.3 | −59.7 | −55.1 | 0.24 | 0 f (0 ms) | no |
| 16 | L | −57.1 | −58.5 | −59.4 | −57.9 | −48.4 | 0.84 | 3 f (96 ms) | no |
| 17* | L | −59.0 | −59.7 | −51.6 | −53.9 | −51.0 | 0.75 | 1 f (32 ms) | no |
| 18 | L | −57.7 | −51.2 | −53.7 | −55.9 | −39.1 | 0.91 | 5 f (160 ms) | no |
| 19 | L | −59.2 | −25.4 | −28.4 | −29.2 | −36.9 | 0.90 | **7 f (224 ms)** | **YES** |
| 20 | S | −60.7 | −60.7 | −50.2 | −52.7 | −60.1 | 0.21 | 0 f (0 ms) | no |
| 21 | L | −58.1 | −58.9 | −59.3 | −59.4 | −49.3 | 0.90 | **8 f (256 ms)** | **YES** |
| 22 | L | −58.7 | −59.9 | −60.1 | −60.0 | −46.1 | 0.94 | 4 f (128 ms) | no |
| 23 | L | −59.2 | −54.8 | −38.1 | −41.0 | −24.4 | 0.99 | **12 f (384 ms)** | **YES** |
| 24 | L | −45.9 | −48.6 | −42.2 | −44.9 | −59.2 | 0.37 | 0 f (0 ms) | no |
| 25 | L | −59.7 | −59.3 | −58.8 | −59.8 | −59.1 | 0.05 | 0 f (0 ms) | no |
| 26 | L | −58.5 | −58.2 | −58.5 | −58.6 | −57.7 | 0.05 | 0 f (0 ms) | no |
| 27 | S | −57.1 | −29.0 | −32.0 | −35.0 | — | 0.81 | 3 f (96 ms) | no |
| 28 | S | −58.1 | −56.8 | −58.1 | −58.6 | −59.8 | 0.04 | 0 f (0 ms) | no |
| 29 | L | −56.5 | −51.2 | −53.9 | −56.0 | −51.2 | 0.21 | 0 f (0 ms) | no |

**Where the self-interrupts start.** Only clip 06's qualifying run starts at the initial onset
(t ≈ onset+99 ms, 14 frames). The other four start mid-utterance, 1.0–2.4 s after onset
(13: +0.96 s; 19: +1.12 s; 21: +1.53 s; 23: +1.85 s and +2.43 s), i.e. at speech re-onsets after
intra-utterance pauses. VAD reached p ≥ 0.5 at some point during playback in **20/30 clips**.

**What the bursts are (measured, mechanism not identified).** 70 capture 100 ms bins above
0.01 RMS occur during playback across 20 clips, and **none** in any pre-roll, tail, or the
room-floor capture — they are playback-triggered. Inspected bursts are short decaying tonal
ringing: dominant frequency 380–520 Hz per burst (e.g. clip 05 at 4.35–4.45 s: autocorrelation
0.92 at period 100 samples = 480 Hz, exponentially decaying), peaks frequently at exactly
±0.500 (the post-AEC path ceiling — the same ceiling seen in session4 owner peaks). Local
waveform correlation with the aligned playback segment is low (median |coef| 0.12 over the 70
bursts; 17% above 0.3; a few segments reach 0.53–0.57), log-spectral magnitude correlation is
moderate-to-high (0.54–0.88 on the largest bursts), and whisper (`base.en`) on the burst audio
mostly returns "(static)"/"[buzzing]" fragments, not intelligible playback text. So the
residual is **not** intelligible echo — it is post-AEC tonal burst energy that Silero reads as
speech. Whether the mechanism is speaker/room resonance ringing excited by speech transients,
AEC3 divergence/re-convergence after far-end pauses, or another path is **inferred, not proven**
by this spike; a persistent-stream harness and a no-DSP control are the follow-ups that would
separate them. Note the harness difference honestly: production `tars-audio`/`tars-tts` will
hold persistent PipeWire streams, whereas this spike (per the brief) starts a fresh
`pw-record`/`pw-play` per clip. Mid-clip bursts occur inside a single `pw-play` stream, so
stream connect/disconnect does not explain them, but the initial-onset bursts could in
principle be affected by stream start-up.

## 7. Summary numbers and margins

| Window | Resid RMS median (dBFS) | Resid RMS max (dBFS) | Reduction vs playback, median (range) |
|---|---|---|---|
| onset 50 ms | 0.00124 (−58.2) | 0.0362 (−28.8, clip 08) | −33.1 dB (−42.2…−9.8) |
| onset 100 ms | 0.00128 (−57.9) | 0.0558 (−25.1, clip 08) | −37.1 dB (−45.9…−9.1) |
| onset 200 ms | 0.00205 (−53.8) | 0.0395 (−28.1) | −36.2 dB (−50.7…−9.8) |
| onset 400 ms | 0.00181 (−54.8) | 0.1134 (−18.9, clip 06) | −36.5 dB (−49.5…−0.8) |
| steady (>500 ms) | 0.00498 (−46.1) | 0.0647 (−23.8, clip 05) | −25.6 dB (−40.0…−3.4) |

Margins (owner RMS ÷ resid RMS, dB; positive = residual below owner speech):

- Onset 400 ms, median clip: **+26.5 dB** vs recomputed owner median (0.0383), **+18.3 dB**
  vs the quoted low owner RMS (0.015).
- Onset 400 ms, worst clip (06): **−9.4 dB** vs owner median, **−17.6 dB** vs 0.015 —
  residual RMS *above* owner speech level.
- Onset 50 ms, worst clip (08): −7.6 dB vs 0.015 (+0.5 dB vs owner median 0.0383).
- Steady, worst clip (05, 0.0647): −4.6 dB vs owner median.

The distribution is bimodal: most clips' onsets are at the room floor (~0.001 RMS), and a
minority carry bursts one to two orders of magnitude larger. Medians alone would have hidden
the gate failure; the gate is on the worst clip, and it fails there.

## CORRECTIONS

1. **S1's −74.1 dB bleed reduction does not transfer to speech.** That figure remains a true
   measurement *of a steady 300 Hz tone at steady state* (not re-measured here), but with the
   real Piper + DSP chain the reduction vs the playback signal is a median of only
   **−33…−37 dB in onset windows and −25.6 dB in steady-state speech**, with worst-case windows
   at −0.8 dB (onset 400 ms, clip 06). S1's conclusion that "§4.4 / §5.1 stand as written"
   because "the post-AEC residual is 60+ dB below the owner's likely speech level" is
   **superseded for speech**: the ≤400 ms barge-in criterion is not met (see gate above), and
   M2 ships barge-in off per plan §0b. The −74.1 dB number itself is not retracted; its
   generalisation to speech onsets/steady speech is.
2. **The DSP chain as specified does not reach −16.0 LUFS.** Raw output measures
   −18.2…−21.3 LUFS per clip (median −20.1). Reaching target needs +2.2…+5.3 dB of makeup
   gain, but the chain's limiter already binds true peak at −1.5 dBTP on the loudest clips, so
   the makeup cannot simply be appended after `alimiter`. Either the limiter/mac makeup inside
   the graph is rebalanced, or the target is restated. (All levels above are at the un-boosted
   chain output; boosting playback toward −16 LUFS would raise speaker level and cannot be
   assumed to improve leak — it was excluded by the gain ≤ 1.0 rule.)
3. **Owner-speech RMS range is definition-dependent.** Recomputed on `session4` with S3's
   Silero voiced-frame definition: RMS 0.0286–0.0547 (median 0.0383), not ~0.015–0.041. The
   quoted range is consistent with span/whole-file RMS including pauses. Margins in §7 give
   both; no conclusion changes (worst-case margins are negative against either reference).
4. **S3's beep-leak finding is corroborated in kind, not in scale.** S3 measured an espeak
   "beep" onset leaking to peak 0.5003 and VAD-triggering in 24/30 clips for 32–224 ms. With
   the real TTS chain: VAD ≥ 0.5 in 20/30 clips during playback, and **≥200 ms sustained in
   5/30** — i.e. the real chain is not better than the beep suggested; on the sustained-run
   criterion it is worse. The residual content differs (tonal ringing bursts, not intelligible
   voice), so S3's peak-based framing should not be reused for speech.

## What this does not establish

- Mechanism of the tonal bursts (see §6) — needs a persistent-stream rerun and controls
  (no-DSP Piper, raw tone/speech at matched level) before any AEC parameter change.
- Whether a different AEC configuration (filter length, `delay_agnostic`, suppressor level),
  a playback-level reduction, or an onset re-trigger guard in `tars-audio` would clear the
  gate. Those are M2 design inputs, not conclusions of this measurement.
- Double-talk performance: nothing here measures owner speech *over* playback.
