# S1b2-level / Spike 0b-3 evidence — playback-level experiment on `dsp30` (§5 proposal 1)

Measured on the robot (`tars`, `192.168.254.156`): Raspberry Pi 5, same room/device as 0b-2.
Capture window 2026-12-14 14:20–14:34 robot local time, temperature 60.4–62.6 °C,
`vcgencmd get_throttled = 0xe0000` throughout (historical bits only, unchanged).
**No PipeWire/AEC configuration was changed** (graph snapshot re-verified after the runs:
`webrtc.extended_filter=true` still, echo-cancel module args identical to 0b-2).
Scripts and raw data on the robot: `~/tars-spike/s1b3_prep.py`, `s1b3_analyze.py`, the exact
0b-2 harness `~/tars-spike/s1b2_capture.py`; data under `~/tars-spike/s1b3/` (`play/`,
`capture/`, `s1b3_stimuli.json`, `s1b3_results.json`, `graph/graph_snapshot.txt`).
Note: `s1b2_capture.py` hardcodes its output to `s1b2/capture/`; each run's wav/timing files
were moved to `s1b3/capture/` after capture with timing paths patched (recorded in each
timing JSON as `moved_from_s1b2_capture`). No other modification.

**Headline result: −6 dB fails in both runs; −12 dB passes the gate (0/30) in both runs, with a
thin margin (longest run 5 frames vs the 7-frame criterion in both runs). Verdict at the end.**

## 1. Single change made

One change only: the playback signal level, lowered digitally. Everything else is the exact
0b-2 persistent harness and `dsp30` condition — same 30 clips/texts, same concat file
(`s1b2/play/dsp30.wav`, 166.84 s, 1.0 s inter-clip silence, 1.5 s pre-roll), same sink
volume 1.00 (verified via `wpctl status` before and after), same room, persistent
`pw-record` ×2 + one `pw-play --target echo_cancel_sink` per run.

**How the scaling was applied (exactly):** pre-scaled WAV files. Each int16 sample of the
0 dB concat was converted to float (`/32768`), multiplied by the factor, rounded, clipped to
[−32768, 32767], and written as a new 48 kHz mono s16 WAV (`s1b3/play/dsp30_m6.wav`,
`dsp30_m12.wav`). No `pw-play --volume`, no sink/node volume change. Factors:
−6 dB = 10^(−6/20) = 0.5011872336272722; −12 dB = 10^(−12/20) = 0.251188643150958.
Realized gain measured on the written files: −6.000000 dB and −12.000000 dB (file RMS ratio,
0 clipped samples at save). Integrated loudness (ffmpeg loudnorm, whole concat, same
measurement as 0b-2): 0 dB −19.95 LUFS → −6 dB **−25.95 LUFS** → −12 dB **−31.95 LUFS**
(exactly −6.00/−12.00 dB; true peaks −1.50 → −7.50 → −13.50 dBTP). Whole-file RMS
0.0851 → 0.0426 → 0.0214; peak 0.840 → 0.421 → 0.211.

Runs (each bounded by `perl alarm 300` around the capture; all exited 0):
`dsp30_m6a`, `dsp30_m6b` (replication pair at −6 dB), then `dsp30_m12a`, `dsp30_m12b`
(replication pair at −12 dB, run because −6 dB failed). Four runs total, no other condition
re-run. Analysis definitions are 0b-2's verbatim: Silero raw, 512-sample frames at 16 kHz
from capture sample 0, threshold 0.5, self-interrupt ⇔ longest run ≥7 frames (224 ms);
bursts = 100 ms bins of post-AEC RMS >0.01 during playback, contiguous merged; post-AEC
ceiling = samples at exactly |int16| = 16384. Added per the brief: raw-mic clipping =
share of samples |int16| ≥32760, reported over the playback window (and whole capture;
they are within 0.1 pt of each other as clipping occurs only during playback).
Segment/re-onset timing for per-clip scoring is taken from the original 0 dB `dsp30`
stimuli (timing is identical; re-deriving onsets from the scaled file would shift them
through the absolute envelope thresholds).

Alignment: envelope cross-correlation as in 0b-2. Post-vs-raw deltas were −45, −50, −45 ms
for m6a/m6b/m12a (in 0b-2's 35–50 ms range, no fallback needed). m12b's envelope delta was
−25 ms with weak post correlation (r-proportional value 0.586 vs 57.4 raw — expected when
the AEC cancels well); the estimate was accepted (within the pre-set 20–70 ms sanity band),
but a ±15 ms offset uncertainty (~½ VAD frame) applies to m12b. Its margin is 2 frames, so
this uncertainty cannot flip its gate result, but it is recorded.

Room floor (pre-playback portion of each capture, measured — no unmeasured "silence"):
post-AEC RMS 0.00049–0.00144, raw RMS 0.00597–0.00862 across the four runs (0b-2 ranges:
post 0.00040–0.00057, raw 0.00602–0.00629; two of these runs, m6a and m12b, show a higher
post floor/peak in the 1.7 s pre-roll, consistent with a stream-start transient in that
window — disclosed, not used anywhere).

## 2. Before/after table

Baseline rows are 0b-2's published `dsp30`/`dsp30b` (S1b2 §3), except the raw-clipping
column, recomputed here with the ≥32760 definition over the playback window from the
preserved 0b-2 captures (411263 and 407593 clipped samples = 5.14 % and 5.09 % of
playback-window samples — consistent with 0b-2 §4.1's "≈4–5 %").

| Condition (playback level) | LUFS | Self-int | Longest VAD run | Frames ≥0.5 | Bursts | Max burst RMS | Post samples at ±16384 | Raw-mic clipping during playback (\|int16\| ≥32760) |
|---|---|---|---|---|---|---|---|---|
| `dsp30` 0 dB (0b-2) | −19.95 | **2/30** (02, 03) | 18 f (576 ms) | 119 | 36 | 0.214 | 1527 | 411263 (**5.14 %**) |
| `dsp30b` 0 dB (0b-2) | −19.95 | **1/30** (15) | 11 f (352 ms) | 57 | 39 | 0.249 | 1062 | 407593 (**5.09 %**) |
| `dsp30_m6a` −6 dB | −25.95 | **1/30** (29) | **46 f (1472 ms)** | 92 | 27 | 0.190 | 853 | 115531 (**1.44 %**) |
| `dsp30_m6b` −6 dB | −25.95 | **4/30** (0, 1, 2, 6) | 14 f (448 ms) | 59 | 53 | 0.253 | 746 | 115389 (**1.44 %**) |
| `dsp30_m12a` −12 dB | −31.95 | **0/30** | 5 f (160 ms) | 19 | 22 | 0.047 | 0 | 2419 (**0.030 %**) |
| `dsp30_m12b` −12 dB | −31.95 | **0/30** | 5 f (160 ms) | 44 | 41 | 0.100 | 0 | 2622 (**0.033 %**) |

Replication variance is real and large at −6 dB (1/30 then 4/30; longest runs 46 f then
14 f) — comparable to 0b-2's 0 dB spread (2/30, 1/30). At −12 dB both runs pass with the
same longest run (5 f, hit in 1 clip in m12a and 4 clips in m12b). No run at any level
contains a post-AEC sample above 16384.

Clipping check (the mechanism the brief asked to verify actually went away): yes, and
monotonically. Raw-mic samples at |int16| ≥32760 during playback: 5.1 % (0 dB) → 1.44 %
(−6 dB) → 0.030 % (−12 dB, 2419/2622 samples per ~8.0 M-sample window; peak raw still
reaches 1.0 in isolated samples, hence non-zero, but the sustained full-scale clipping is
gone). Corroborated by raw-mic RMS during playback: 0.378 (0 dB) → 0.269 (−6) → 0.153
(−12). Note −6 dB halved the digital signal but raw RMS fell only to 0.71× of 0 dB — at
0 dB the clipping itself was compressing the measured RMS, and at −6 dB 1.44 % of samples
still clip; the mic path is deeply nonlinear at both 0 and −6 dB.

What did *not* happen at −12 dB: bursts did not vanish (22 and 41 bursts, vs 36/39 at
0 dB). They shrank (max RMS 0.047/0.100 vs 0.214/0.249; zero ±16384 ceiling samples vs
1527/1062) and no burst sustained VAD ≥0.5 for ≥7 frames. Burst dominant frequencies at
−12 dB remain in the same few-hundred-Hz band as 0b-2 (medians in `s1b3_results.json`).

## 3. The product cost (required honesty)

Lowering digital gain into the same sink at volume 1.00 is acoustically equivalent to
turning the speaker down: the only lever exercised here is absolute acoustic level in the
room, and the AEC's far-end reference sees the same program at that level. There is no
separate "digital" version of this change available in production — shipping at −12 dB
means the robot speaks at one quarter of the 0 dB amplitude.

- Loudness: playback integrates **−31.95 LUFS against the design's −16 LUFS target**
  (−15.95 dB under target). Even the failing 0 dB baseline (−19.95) was already ~4 dB
  under target; −12 dB puts it ~16 dB under.
- Level vs the owner: voiced-segment RMS of the play files (speech clips only, intra-clip
  pauses included) is 0.0948 (0 dB) → 0.0475 (−6) → **0.0238 (−12)**. Owner speech median
  RMS is 0.0383 (S3, per brief). At −12 dB the robot's speech measures **−4.1 dB relative
  to the owner's median speaking level** (whole-concat RMS 0.0214 is −5.1 dB). At 0 dB it
  was +7.9 dB above the owner's median.
- Level vs the room: raw-mic room floor RMS measured 0.0060–0.0086 in these runs; the
  −12 dB playback bleed at the raw mic is RMS 0.153, i.e. still ~+25 dB over the floor —
  plainly audible in this room, not near inaudible. (Post-AEC floor 0.0004–0.0014.)
  Audibility to a listener at a distance was not measured in this spike; the LUFS/RMS
  figures above are the measured proxies, and −31.95 LUFS is far below any normal speech
  playback target (-16 LUFS design). Whether that is acceptable product-wide (e.g. in a
  quiet room at close range) is a product decision, not settled by this measurement.

## 4. Verdict

**PASS at −12 dB (barge-in could ship at this level)** — by the stated gate: 0/30
self-interrupting clips in two independent persistent-stream runs at −31.95 LUFS, longest
VAD run 5 frames (160 ms) vs the 7-frame/224 ms criterion, with the raw-mic clipping that
made the echo path nonlinear reduced from 5.1 % to 0.03 % of samples. −6 dB does not pass
(1/30 and 4/30) despite cutting clipping to 1.44 %, so the useful threshold lies between
−6 and −12 dB; this spike did not test −8/−9/−10 dB.

Caveats that must travel with the PASS:
1. **Margin is thin.** Both −12 dB runs hit exactly 5 frames (threshold 7). One worse
   episodic burst in a third run could fail it; n=2 runs is the same replication depth
   0b-2 had, and run-to-run variance at −6 dB was large (1/30 → 4/30).
2. **Bursts persist at −12 dB** (22–41 per run); they are smaller and no longer sustain
   VAD, but the AEC still fails episodically. This is a level workaround below the
   failure, not a repair of the failure.
3. **Product cost is severe**: −31.95 LUFS vs the −16 target, robot speech ~4 dB below
   the owner's median level. Shipping barge-in at this level means shipping the robot
   quiet. Owner decision.
4. Double-talk (owner speech over playback) remains unmeasured at every level, as in 0b-2.

Level/clipping is therefore **not** exonerated — it is a real lever with a quantified
price. The alternative lever (§5 proposal 2, `webrtc.extended_filter=false`) remains
untested and, if it passes at 0 dB (−19.95 LUFS), would be strictly preferable.

## Limitations

Single session/room/device (same as 0b-2, for the before/after to be fair); AEC state at
each run start uncontrolled (order was m6a, m6b, m12a, m12b — any slow drift would bias
against later runs, which are the ones that passed, so it cannot manufacture the PASS);
m12b post offset carries ±15 ms uncertainty (§1); loudnorm is whole-concat including
inter-clip silence, as in 0b-2; two runs per level; nothing here measures double-talk,
audibility at a listener position, or any changed AEC configuration.
