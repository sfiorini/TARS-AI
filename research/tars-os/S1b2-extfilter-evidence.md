# S1b2-extfilter / Spike 0b-4 evidence — `webrtc.extended_filter = false` at 0 dB (S1b2 §5 proposal 2)

Measured on the robot (`tars`, `192.168.254.156`): Raspberry Pi 5, same room/device as 0b-2/0b-3.
Capture window 2026-12-14 14:37–14:43 robot local time, temperature 59.8 °C before → 60.9 °C after
run 1 → 59.8 °C after run 2, `vcgencmd get_throttled = 0xe0000` throughout (historical bits only,
unchanged). **No PipeWire/AEC configuration was changed by this spike** — the single change
(`extended_filter true → false`, its PipeWire restart, and graph re-verification) was made by the
orchestrator before the run; see live-config confirmation below.
Scripts and raw data on the robot: exact 0b-2 harness `~/tars-spike/s1b2_capture.py`,
`~/tars-spike/s1b4_run.sh` (runner, CPU sampling), `~/tars-spike/s1b4_analyze.py`; data under
`~/tars-spike/s1b4/` (`capture/`, `s1b4_stimuli.json`, `s1b4_results.json`, `s1b4_cpu.json`,
`s1b4_cpu_idle10s.txt`, `graph/graph_snapshot_{before,after}.txt`, `graph/pw-dump_{before,after}.json`).
Note: `s1b2_capture.py` hardcodes its output to `s1b2/capture/`; each run's wav/timing files were
moved to `s1b4/capture/` after capture with timing paths patched (recorded in each timing JSON as
`moved_from_s1b2_capture`), exactly as 0b-3 did. No other modification.

**Headline result: FAIL. `extended_filter=false` does not pass the gate at 0 dB in either run
(1/30 self-interrupting clips each; longest VAD runs 13 and 28 frames vs the 7-frame criterion),
and is indistinguishable from — on run 2, worse than — the `extended_filter=true` 0 dB baseline.
Verdict at the end.**

## 1. Single change and live-config confirmation

One change only, already in place before run 1: `webrtc.extended_filter = true → false` in
`/etc/pipewire/pipewire.conf.d/echo-cancel.conf` (orchestrator's change; backup
`echo-cancel.conf.bak.20261214-extfilter`), PipeWire restarted. Everything else is the exact 0b-2
persistent harness and `dsp30` condition at **0 dB, no level scaling** — the original
`s1b2/play/dsp30.wav` (166.84 s, whole-file RMS 0.0851, peak 0.840, −19.95 LUFS whole-concat),
same 30 clips/texts, one `pw-record` ×2 + one `pw-play --target echo_cancel_sink` per run,
default sink/source volume 1.00 (verified via `wpctl get-volume @DEFAULT_AUDIO_SINK@` /
`@DEFAULT_AUDIO_SOURCE@` before and after).

Live value confirmed at the start of the run and unchanged afterwards (evidence records the live
value, not the file intent):

- `s1b4/graph/graph_snapshot_before.txt` (14:37) and `graph_snapshot_after.txt` (14:43) both embed
  the full `echo-cancel.conf` with `webrtc.extended_filter = false` (line 15; all other args
  identical to 0b-2: echo_suppression 2, noise_suppression 2, gain_control false,
  high_pass_filter true, delay_agnostic true), `echo_cancel_source`/`echo_cancel_sink` as the
  defaults, and links `echo_cancel_capture ← alsa_input…capture_FL` and
  `echo_cancel_playback → alsa_output…playback_FL`. The extended_filter line is identical
  before/after (`CONFIG_UNCHANGED` check in the snapshot step).
- `pw-dump_{before,after}.json` (live module args) each contain exactly
  `webrtc.extended_filter = false`, once, and no `= true`.

Runs (each bounded by `perl alarm 300` around the capture; both exited 0): `dsp30_efa`,
`dsp30_efb` — two runs of the identical condition (replication; no order swap available/needed for
a single condition). Analysis definitions are 0b-2's verbatim, via `s1b4_analyze.py` (copied from
0b-3's analyzer with only the output dir, stimuli file, condition key and results filename
changed): Silero raw, 512-sample frames at 16 kHz from capture sample 0, threshold 0.5,
self-interrupt ⇔ longest run ≥7 frames (224 ms); bursts = 100 ms bins of post-AEC RMS >0.01
during playback, contiguous merged; post-AEC ceiling = samples at exactly |int16| = 16384;
raw-mic clipping = share of samples |int16| ≥32760 over the playback window.

Alignment: envelope cross-correlation as in 0b-2/0b-3. Post offsets 2.010 s (efa) and 2.110 s
(efb) vs nominal 2.0 s; post lags raw by 35 ms (efa) and 60 ms (efb) — efb is above 0b-2's
35–50 ms range but inside 0b-3's accepted 20–70 ms sanity band, so no fallback override was
applied. Gate robustness to this: the longest overall VAD run is offset-independent (VAD runs over
the whole capture), and both qualifying runs sit well inside their clips (efa clip 5: run at
30.278 s within 26.96–31.85 s; efb clip 11: runs at 63.170/64.418 s within 63.08–68.64 s), so a
±20 ms (<1 VAD frame) offset uncertainty cannot move them to another clip or below 7 frames.

Room floor (pre-playback portion of each capture, measured — no unmeasured "silence"):
post-AEC RMS 0.00054 / 0.00049 (peak 0.0031 / 0.0023), raw RMS 0.00584 / 0.00579 — inside 0b-2's
ranges (post 0.00040–0.00057, raw 0.00602–0.00629), confirming the same room/conditions.

## 2. Before/after table (0 dB, extended_filter true vs false)

Baseline rows are 0b-2's published `dsp30`/`dsp30b` (S1b2 §3; raw-clipping column recomputed in
0b-3 with the ≥32760 definition from the preserved 0b-2 captures).

| Condition (0 dB, −19.95 LUFS) | Self-interrupt | Longest VAD run | Frames ≥0.5 | Bursts | Max burst RMS | Post samples at ±16384 | Raw-mic clipping during playback (\|int16\| ≥32760) |
|---|---|---|---|---|---|---|---|
| `dsp30` extended_filter=true (0b-2) | **2/30** (02, 03) | 18 f (576 ms) | 119 | 36 | 0.214 | 1527 | 411263 (**5.14 %**) |
| `dsp30b` extended_filter=true (0b-2) | **1/30** (15) | 11 f (352 ms) | 57 | 39 | 0.249 | 1062 | 407593 (**5.09 %**) |
| `dsp30_efa` extended_filter=false (0b-4) | **1/30** (05) | **13 f (416 ms)** | 36 | 42 | 0.209 | 457 | 413470 (**5.16 %**) |
| `dsp30_efb` extended_filter=false (0b-4) | **1/30** (11) | **28 f (896 ms)** | 102 | 82 | 0.291 | 3001 | 411744 (**5.14 %**) |

Reading, plainly: run 1 is milder than the baseline pair on frames/bursts/ceiling samples, run 2
is worse on every one of those (frames 102, bursts 82 vs 36/39, max burst RMS 0.291 vs
0.214/0.249, ceiling samples 3001 vs 1527/1062, longest run 28 f = 896 ms — the longest in any
persistent-stream speech run so far). Run-to-run variance at constant config is at least as large
as any between-config difference (already seen at 0b-2 0 dB and 0b-3 −6 dB), so no improvement
from `extended_filter=false` can be claimed from run 1, and run 2 actively contradicts one.
No run at either setting contains a post-AEC sample above 16384; the ±0.5 ceiling count again
tracks loud-residual episodes only.

Sanity control: raw-mic clipping is essentially identical across all four runs (5.09–5.16 % of
playback-window samples). That is expected — the raw capture is upstream of the AEC, so this
confirms playback level/room stimulus were the same and isolates the change to the AEC setting,
rather than being an effect of it. Burst dominant frequencies remain in the same few-hundred-Hz
band (medians 470 Hz / 480 Hz), as in 0b-2/0b-3.

## 3. CPU / observable cost of `extended_filter=false`

Measured cheaply during the runs: cumulative utime+stime jiffies (`/proc/<pid>/stat`, CLK_TCK=100)
of the main `pipewire` process (pid 11181, the echo-cancel module's owner) sampled immediately
before and after each capture, over the full ~171 s run wall time (2 s pre-roll + 166.84 s
playback + 2 s tail):

| Run | Wall (s) | PipeWire CPU (s) | % of one core |
|---|---|---|---|
| `dsp30_efa` | 170.96 | 8.01 (801 jiffies) | **4.69 %** |
| `dsp30_efb` | 171.01 | 8.13 (813 jiffies) | **4.75 %** |
| Idle, no streams, 10 s (`s1b4_cpu_idle10s.txt`) | 10.00 | 0.00 | **0.00 %** |

So the ~4.7 % during-run figure is graph/AEC processing, not background load (idle main pipewire
consumed zero jiffies in 10 s with no streams). Comparison to baseline must be stated honestly: a
controlled A/B CPU measurement was **not** possible in this spike, because re-measuring
`extended_filter=true` would have required changing the config back, which the brief forbids. The
nearest prior figure is S1's 4.6 % of one core during AEC + playback (0b era, `extended_filter=true`
config, different stimulus and a different CPU-sampling method). The 0b-4 numbers are numerically
the same order (4.69/4.75 % vs 4.6 %), so there is **no observable CPU saving or cost** from
`extended_filter=false` at this precision — but that is a cross-study comparison, not a measured
delta. Nothing else observable changed: same graph, same links, same defaults, same volumes,
temperatures and throttled bits as 0b-2/0b-3.

## 4. Verdict

**FAIL (extended_filter is not the lever).** At the normal 0 dB level (−19.95 LUFS) with
`webrtc.extended_filter=false` — the design §5.1 intended value, everything else unchanged —
both persistent-stream runs fail the barge-in gate: 1/30 self-interrupting clips each, longest
VAD runs 13 frames (416 ms) and 28 frames (896 ms) against the 7-frame/224 ms criterion, in the
same range as (run 2: beyond) the `extended_filter=true` baseline of 2/30 at 18 f and 1/30 at
11 f. Barge-in therefore still cannot ship at normal level on this setting. The setting also
shows no observable CPU difference (≈4.7 % of one core during runs, cf. S1's 4.6 % under `true`),
so CPU is not an argument either way; whether the live config stays at the design-intended
`false` or reverts is not decided by this measurement — it has no measured quality benefit.

What stands after 0b-3 + 0b-4: of the two S1b2 §5 proposals, only the level lever passed, at
−12 dB (−31.95 LUFS, 0/30 in both runs, longest 5 f) and with the severe product cost documented
there. `extended_filter` is now tested and exonerated as a gating lever at 0 dB — it neither
causes nor cures the episodic post-AEC bursts. Per §5's ordering, the next config candidate
(`delay_agnostic` separately) would need its own clock-drift argument before testing; none is
asserted here.

## Limitations

Single session/room/device (same as 0b-2/0b-3, for the before/after to be fair); two runs per
setting and run-to-run variance is large (0b-4's own pair spans 36→102 frames ≥0.5), so the
correct claim is "no pass and no consistent improvement", not a precise effect size; AEC state at
each run start uncontrolled (order was efa then efb — any slow drift would bias against efb, the
worse run, so it cannot manufacture the FAIL); efb post offset lags raw by 60 ms (inside 0b-3's
20–70 ms band; gate outcome robust to ±20 ms as shown in §1); loudnorm is whole-concat including
inter-clip silence, as in 0b-2/0b-3; CPU comparison to `true` is cross-study (S1), not a
controlled A/B (§3); nothing here measures double-talk.
