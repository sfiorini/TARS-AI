# S1b2 / Spike 0b-2 evidence — diagnosis of the post-AEC tonal bursts from 0b

Measured on the robot (`tars`, `192.168.254.156`): Raspberry Pi 5, same room/device/level
conditions as 0b unless stated. Capture window 2026-12-14 13:55–14:13 robot local time,
temperature 63.4 °C before → 61.2 °C after, `vcgencmd get_throttled = 0xe0000` throughout
(historical bits only, unchanged). **No PipeWire/AEC configuration was changed.**
Scripts and raw data on the robot: `~/tars-spike/s1b2_prep.py`, `s1b2_capture.py`,
`s1b2_analyze.py`; data under `~/tars-spike/s1b2/` (`play/`, `capture/`,
`s1b2_stimuli.json`, `s1b2_results.json`, per-condition `*_timing.json`,
`graph/graph_snapshot.txt`, `graph/pw-dump.json`).

**Headline result: the gate still fails with persistent streams, with and without the DSP
chain. Barge-in stays off** (recommendation and reasoning at the end).

## 1. Harness (what "persistent" means here, exactly)

Per condition, one process of each was started once and held open for the whole run:

- capture post-AEC: `pw-record --target echo_cancel_source --rate 48000 --channels 1 --format s16`
- capture raw mic, simultaneously: `pw-record --target alsa_input.usb-Solid_State_System_Co._Ltd._USB_PnP_Audio_Device_000000000000-00.analog-stereo …`
  (there is no `tars_mic_raw` node on this system; that ALSA node name is the raw source,
  verified equivalent-feeding in `pw-link -l`: it is the node feeding `echo_cancel_capture:input_MONO`)
- playback: one `pw-play --target echo_cancel_sink <concat.wav>` for the entire condition.

So no `pw-play`/`pw-record` spawn or disconnect occurs between clips inside a condition —
unlike 0b. Between clips inside a concat file there is 1.0 s of digital silence (the stream
stays connected and keeps clocking silence as reference). 2 s pre-roll and 2 s tail per run.
`pw-cat` was considered; `pw-play`/`pw-record` (PipeWire's own sample tools) were used because
they are the exact tools 0b used, isolating the spawn-vs-persistent variable. `sounddevice`
is not installed in the spike venv.

**AEC graph on record** (`s1b2/graph/`): `echo_cancel_capture ← alsa_input…capture_FL`,
`echo_cancel_playback → alsa_output…playback_FL`, defaults `echo_cancel_sink`/`echo_cancel_source`
at volume 1.00. `/etc/pipewire/pipewire.conf.d/echo-cancel.conf` sets
`webrtc.echo_suppression_level=2`, `webrtc.noise_suppression_level=2`, `webrtc.gain_control=false`,
`webrtc.extended_filter=true`, `webrtc.high_pass_filter=true`, `webrtc.delay_agnostic=true`.
Note `extended_filter=true` differs from design §5.1's intended `false` (recorded, not changed).

**Alignment.** Each capture was aligned to its known playback file by 5 ms envelope
cross-correlation in a ±0.75 s window around the nominal (monotonic-timestamp) lag of 2.0 s.
Raw-mic offsets were 1.975–2.060 s with correlation driven by the loud bleed. Post-AEC offsets
were 2.065–2.100 s in five of six runs (post lags raw by 35–50 ms, corroborated for dsp30 by
waveform correlation: top post bursts correlate with the raw capture at +0.038…+0.050 s,
coefficients 0.35–0.53). **Exception, disclosed:** for the first `raw30` run the post envelope
peak fell at +360 ms post-vs-raw but with weak correlation (r = 0.049, vs a local peak at
+25 ms of r = 0.038; dsp30's true peak is r = 0.159) and per-burst waveform correlation did not
corroborate it. That run's post offset was therefore set to raw+0.040 s (the value in the other
runs); raw30 timing/lag statistics carry an estimated ±30 ms uncertainty. Burst counts, VAD
runs and ceiling counts do not depend on this choice. **The first analysis pass (which used the
2.415 s offset for raw30) was superseded by the re-analysis with the override; no numbers from
it are used below.**

VAD and burst definitions are 0b's verbatim: raw Silero, 512-sample frames at 16 kHz from
capture sample 0, threshold 0.5, self-interrupt ⇔ longest run ≥7 frames (224 ms ≥ 200 ms
criterion); bursts = 100 ms bins of post-AEC RMS > 0.01 during playback, contiguous bins merged.

Room floor (pre-playback portion of each persistent capture, measured): post-AEC RMS
0.00040–0.00057 / peak ≤0.0028; raw RMS 0.00602–0.00629. No "silence" claim below is unmeasured.

## 2. Stimuli and levels (matched, same playback gain throughout)

All conditions played at the same sink volume (1.00) as 0b. Speech conditions use the same 30
texts/clips as 0b.

| Condition | Playback file | Whole-file RMS | Peak | Integrated loudness (whole concat) |
|---|---|---|---|---|
| `dsp30` / `dsp30b` | 0b `play/p_XX.wav` (design §6.2 DSP chain, 0b gain trims) concatenated | 0.0851 | 0.840 | −19.95 LUFS, TP −1.50 dBTP |
| `raw30` / `raw30b` | raw Piper resampled 48 kHz, **per-clip RMS-matched** to the corresponding DSP play file | 0.0840 | 0.990 | −20.21 LUFS, TP −0.04 dBTP |
| `tone_raw` | synthetic (below) | 0.0853 | 0.450 | −19.88 LUFS, TP −6.90 dBTP |
| `tone_dsp` | §6.2 DSP graph applied to `tone_raw`, then overall RMS-matched (−3.55 dB) | 0.0853 | 0.457 | −19.72 LUFS, TP −6.81 dBTP |

Raw30 matching detail, disclosed: 11 of 30 clips would have peaked above 0.99 at exact RMS
match (uncapped peaks 1.00–1.08, because raw Piper is peak-normalised with a higher crest
factor than the compressed DSP output); those were peak-capped at 0.99, leaving their RMS
0.1–0.8 dB below exact match. All other clips match their DSP counterpart's RMS exactly.

`tone_raw` construction (48 kHz, RMS = 0.10 during every "on" segment — the voiced level of
the speech conditions): 12× (500 Hz tone, 0.9 s) and 12× (band-passed 180–4800 Hz noise, 0.9 s)
alternating with 0.35 s pauses, then 8 s continuous tone and 8 s continuous noise.
`tone_dsp` is the same file through the full §6.2 graph (rubberband shifts the tone to ≈472 Hz).

Run order (relevant to §4.2): `dsp30`, `raw30`, `tone_raw`, `tone_dsp`, then a **swapped-order
replication pair** `raw30b`, `dsp30b`. There is no claim that AEC state was identical at each
run start (PipeWire AEC state persistence across stream disconnects was not directly measured);
the swapped pair is the control for order.

## 3. Per-condition results

Self-interrupt = a clip/unit whose longest post-AEC VAD run ≥0.5 reaches ≥7 frames (224 ms).
Peak-vs-ceiling: post-AEC samples at exactly |int16| = 16384 (= float ±0.500); **no run, in
0b or here, contains a single post-AEC sample above 16384.**

| Condition | Streams | Bursts (100 ms bins >0.01 RMS, merged) | Max burst RMS | Longest VAD run ≥0.5 | Frames ≥0.5 | Self-int units | Post peak (bursts ≥0.499) | Samples at ±16384 |
|---|---|---|---|---|---|---|---|---|
| 0b DSP, per-clip spawn (reference) | pw-play/record per clip | 70 | 0.194 | 14 f (448 ms) | — (5 clips) | **5/30** | 0.500 | clips 05,06,07,23 hit exactly 16384; none above |
| `dsp30` | persistent | 36 | 0.214 | **18 f (576 ms)** | 119 | **2/30** (clips 02, 03) | 0.500 (12 bursts) | 1527 |
| `dsp30b` | persistent | 39 | 0.249 | **11 f (352 ms)** | 57 | **1/30** (clip 15) | 0.500 (3 bursts) | 1062 |
| `raw30` | persistent | 12 | 0.142 | 5 f (160 ms) | 13 | 0/30 | 0.500 (1 burst) | 19 |
| `raw30b` | persistent | 24 | 0.160 | **9 f (288 ms)** | 17 | **1/30** (clip 02) | 0.500 (3 bursts) | 127 |
| `tone_raw` | persistent | 13 | 0.389 | 1 f (32 ms) | 1 | 0/26 units | 0.500 (3 bursts) | 5604 |
| `tone_dsp` | persistent | 4 | 0.370 | 0 f | 0 | 0/26 units | 0.500 (1 burst) | 1463 |

Persistent streams improve on 0b's per-clip spawn (DSP: 5/30 → 1–2/30 self-interrupting clips,
longest run 14 f → 11–18 f) but **do not pass the gate in either speech condition** — raw
Piper at matched RMS also fails once in two runs (raw30b clip 02, 9 frames).

## 4. Mechanism evidence

### 4.1 The ±0.5 ceiling is after the AEC, not speaker/mic clipping

- Post-AEC captures in every condition (and every 0b clip): maximum |int16| is exactly 16384,
  count above it is **0**, count at it ranges 19–5604 depending on how much loud residual occurred.
  Owner speech in S3 also peaked at 0.5003 after resampling — same path ceiling for any loud
  post-AEC signal, independent of source.
- The raw mic capture (simultaneous, same instants) behaves completely differently: peak 1.000,
  with 0.76M–1.38M samples above |int16| 16384 per run and 313k–411k samples at full-scale
  clipping (|int16| ≥ 32760, ≈4–5 % of all samples in the speech runs). The speaker/mic path
  *does* saturate — at ±1.0, in the raw capture — but it does not create the ±0.5 value.
- Conclusion: ±0.500 is a hard digital ceiling in the post-AEC path (`echo_cancel_source`
  output scaling inside the PipeWire echo-cancel module). It is a symptom/limiter of loud
  residual, not its cause. The separate, real problem is raw-mic clipping at ±1.0 during
  playback, which makes the echo path nonlinear (see 4.4).

### 4.2 Persistent streams are not the fix; stream spawn is not the root cause

Bursts persist under held-open streams in every speech run (12–39 per run, spread across the
whole run in the b-runs: dsp30b bursts from t = 15 s to 162 s of playback, its qualifying
VAD cluster at t ≈ 86 s). Per-clip spawning in 0b made it worse (5/30 vs 1–2/30), so spawn
transients aggravate, but holding streams open does not clear the gate. The dsp30 first-run
concentration of all ≥5-frame runs in clips 02–03 (t < 18 s) did **not** reproduce in dsp30b;
do not read a simple "AEC convergence time" story into it. Second runs in each order had fewer
≥0.5 frames than first runs (dsp 119→57 in swapped order positions; raw 13 vs 17) — some
run-order/state effect exists, but it does not explain the failures, which occur in both orders.

### 4.3 The DSP chain aggravates but does not cause the bursts; its own ringing is small

- DSP speech produces more and louder bursts than RMS-matched raw speech **in both run orders**:
  pair 1 — bursts 36 vs 12, ≥0.5 frames 119 vs 13, ±16384 samples 1527 vs 19;
  pair 2 (swapped) — bursts 39 vs 24, ≥0.5 frames 57 vs 17, ±16384 samples 1062 vs 127.
- But raw speech alone still bursts and fails the gate once (raw30b). The chain is neither
  necessary nor sufficient.
- Offline, the played files themselves do not ring at anything like burst level: in
  `tone_dsp`'s played file, RMS 0–50 ms after abrupt tone/noise offsets has median 0.0027,
  max 0.0065 (vs post-AEC burst RMS up to 0.25); speech play-file pause tails are similar for
  DSP and raw (median 0.0155 vs 0.0169, dominated by natural phoneme offsets). A "DSP filter
  ringing excited by transients" mechanism cannot produce 0.14–0.25 RMS bursts from ≤0.007 RMS
  tails in the source file. The DSP condition's excess is more plausibly its compressed,
  sustained-loud character (lower crest factor at matched RMS → more time at high echo level
  into a clipping mic) — **inferred, not isolated** by this spike.

### 4.4 Timing: bursts happen during loud voiced playback, not at pause offsets

- Burst bins mostly start **>400 ms after** the last ≥80 ms-pause re-onset in the playback
  file (dsp30: 26/35; dsp30b: 28/39; raw30: 10/12; raw30b: 16/24). Play-file RMS inside burst
  windows is high (medians 0.07–0.11). Qualifying VAD runs are mixed: some clusters start
  16–112 ms after a re-onset (dsp30b at t ≈ 86.8 s; raw30b's run at +79 ms), others 0.8–2.5 s
  after any ≥80 ms-pause re-onset (most dsp30 runs).
- Inside the ≥300 ms pauses of the playback file, post-AEC is clean: first-100 ms-of-pause
  post RMS median 0.0004, max 0.0041 (60+ pauses per run), while the raw capture's pause tails
  are larger (median 0.009–0.010, max 0.049) — room/speaker decay exists in the mic signal but
  the AEC path suppresses it during pauses; bursts are not pause ringing leaking through.
- During top dsp30 bursts, the post-AEC waveform correlates 0.35–0.53 with the simultaneous
  raw mic capture at the +50 ms AEC latency. The burst is substantially the real (loud,
  clipped) mic echo passing through uncancelled during those segments — episodic AEC
  suppression failure during loud voiced playback, not an artefact synthesised downstream.
- Burst dominant frequencies remain 370–840 Hz with medians 470–490 Hz in all speech
  conditions (DSP and raw alike), i.e. the residual spectrum is shaped by something common
  to both — speaker/room/mic response around ≈470 Hz is consistent with this, as is AEC3
  residual shaping. **These two are not separated by this spike.**
- The tone conditions prove episodic failure is not speech-specific: against a steady 500 Hz
  tone whose raw mic RMS is 0.84 (clipped), post-AEC *median* 100 ms RMS per section is
  ≈0.0003 (AEC usually cancels it) but individual bins reach 0.41. Yet Silero essentially
  ignores pure tone/noise residual (longest run 1 frame in tone_raw, 0 in tone_dsp):
  loud residual alone does not trip the barge-in gate — speech-shaped residual does.

### 4.5 What the data supports vs what remains inferred

Supported (measured): ±0.5 ceiling is post-AEC/digital; raw mic clips at ±1.0 heavily during
playback; bursts persist with persistent streams, with and without DSP; DSP speech is worse
than RMS-matched raw speech in both orders; the played DSP files' own pause tails are ≤0.007 RMS
and cannot explain burst magnitudes; bursts occur mainly during loud voiced segments and are
waveform-correlated with the raw mic echo; pure tone/noise residual, however loud, does not
sustain VAD ≥0.5.

Inferred (not proven): episodic AEC3 divergence/under-suppression during loud, mic-clipped
echo is the proximate mechanism, with a ≈470 Hz common-path resonance shaping the residual.
AEC state persistence across stream disconnects, and exactly why DSP speech aggravates
(crest/sustained level vs spectral shaping after rubberband/EQ), remain open.

## 5. Recommendation

**(ii) Keep barge-in off.** The ≤400 ms / ≥200 ms-sustained criterion fails under production-like
persistent streams for the shipping DSP chain (1–2 of 30 clips in both runs, longest run 576 ms)
and cannot be attributed to the spike harness's per-clip spawning. A warm-up/convergence guard
(design §4.4) alone is **not** sufficient: qualifying runs occur throughout a persistent run,
e.g. dsp30b at t ≈ 86 s.

Concrete next experiments, in order, each a single change measured with this same harness
(proposals — none was tested here, per the no-config-change rule):

1. **Playback-level test (−6 dB, then −12 dB if needed) on `dsp30`.** Rationale: the raw mic
   is at full-scale clipping for ≈4–5 % of samples during playback, so the echo the AEC must
   model is nonlinear; if bursts collapse at −6 dB the lever is real but it is a product
   trade (audibility; note playback already measures −19.95 LUFS against a −16 target), not a
   free fix. If they do not collapse, level/clipping is exonerated and this path closes.
2. **Config test: `webrtc.extended_filter = false`** (the design §5.1 value; the live config
   has `true`), everything else unchanged, same `dsp30` harness. Test `delay_agnostic`
   separately only if a clock-drift argument is produced; do not stack changes.

Until one of these passes 30/30 clips (and short acks) under persistent streams, barge-in
ships off per plan §0b. Double-talk (owner speech over playback) remains unmeasured.

## CORRECTIONS to 0b framing

1. **"Bursts at speech re-onsets mid-utterance" is not the general timing pattern.** In
   persistent runs most burst bins start >400 ms after the last ≥80 ms-pause re-onset, i.e.
   during continuous voiced stretches; only some qualifying VAD clusters abut a re-onset.
   AEC re-convergence after far-end pauses is at most a contributing episode type, not the
   mechanism. (0b's run-start observations for its five clips are not contradicted; the
   generalisation from them is.)
2. **Persistent streams do not fix it.** 0b left open whether stream spawn explained the
   bursts; it does not — spawn aggravates (5/30 → 1–2/30 when removed) but the gate still
   fails. Mid-clip bursts were never spawn artefacts, as 0b already noted.
3. **The ±0.500 ceiling is located:** it is a hard digital ceiling in the post-AEC path
   (zero samples above 16384 in every capture, while the simultaneous raw mic exceeds 0.5 in
   up to 30 % of samples and clips at ±1.0). It is not speaker clipping and not "float
   scaling of the residual" in any benign sense — loud residual is clipped at exactly ±0.5
   downstream of the AEC.
4. **DSP-chain ringing is demoted as a suspect.** The chain's own post-offset tails in the
   played files are ≤0.007 RMS on synthetic bursts (an order of magnitude below burst RMS);
   DSP speech is worse than raw at matched RMS, but raw speech also fails, so the chain is an
   aggravator (plausibly via sustained level into a clipping mic), not the source.
5. **No convergence-time effect is established.** The first dsp30 run's failures clustered in
   clips 02–03; the replication (dsp30b, swapped order) failed at clip 15 with no early
   cluster. Run-order/state effects on VAD frame counts exist but are not characterised;
   neither "wait for convergence" nor "first-run artefact" explains the b-runs.

## Limitations

Single session/room/device; AEC state at each run start uncontrolled (order effects noted,
mitigated by the swapped pair, not eliminated); raw30 post offset is an override (±30 ms, see
§1); tone/noise segments match RMS-on but not speech crest factor; loudnorm is whole-concat
(includes inter-clip silence; per-clip 0b values in `s1b_results.json` remain the reference);
nothing here measures double-talk or a changed AEC configuration.
