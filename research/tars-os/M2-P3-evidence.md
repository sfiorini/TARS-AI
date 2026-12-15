# M2 P3 evidence — `tars-tts` process (warm Piper, DSP, cancel, ack clip)

Measured on the robot (`tars`, `192.168.254.156`): Raspberry Pi 5, Debian 13,
ffmpeg 7.1.5 (`rubberband` present), PipeWire 1.4.2. Code under test:
TARS-OS `main` @ `0c6c238` (P3 parts 1–3 + 2 fixes), synced single-source to
`~/tars-os-test` (the deployed `~/TARS-OS` was **not** touched). Piper ran
from the spike venv `~/tars-tts-spike/.venv` (`piper-tts 1.9.1`,
GPL-3.0-or-later) with `PYTHONPATH=~/tars-os-test/src` and the voice at
`~/tars-tts-spike/models/en_US-joe-medium.*` (CC0, sha256 in
`models/piper-joe-medium.sha256`). Scripts + raw JSON/WAVs on the robot:
`~/tars-spike/p3_evidence.py`, `p3_play.py`, `p3_play3.py`, `p3_play4.py`,
`p3_abort.py`, `p3_tail.py`, `dbgplay*.py`; data under `~/tars-spike/p3/`
(`results.json`, `playback*.json`, `abort.json`, `tail.json`, `out/*.wav`,
`cap*.wav`).

Suites: laptop **767 passed / 3 skipped**; Pi **770 passed**; mypy strict
clean (15 files); ruff clean. (The ffmpeg-chain test skips on the laptop —
its ffmpeg lacks `rubberband` — and runs for real on the Pi.)

## 1. Loudness — S1b CORRECTION #2 resolved by rebalance

Method: per clip, `ffmpeg loudnorm=I=-16:TP=-1.5:print_format=json`
(`input_i`/`input_tp`). "Before" = raw Piper through the original S1b v1
graph (makeup 3 dB). "After" = production v2/v3 chain. Two measured quirks
forced the shipped shape:

- ffmpeg `alimiter` **auto-level (default `level=1`) defeats `limit` when
  driven hard**: a 440 Hz sine ×20 into `limit=0.5` peaks at 1.000 with
  `level=1`, exactly 0.500 with `level=0`. The shipped chain sets
  `level=0`.
- Reaching −16 LUFS at TP ≤ −1.5 dBTP needs ~4 dB crest reduction on this
  voice (raw median −20.1 LUFS at TP −1.5), i.e. heavy compression. That
  pumping is the honest cost of the target; a gentler chain exists at
  ~−18.5 LUFS (sweep w1: median −18.85, TP ✓) if the target is restated.

Sweep (offline, same 30 S1b raws; then the 6 P3 texts' raws). Winner
**xmid**: `acompressor threshold=-27dB ratio=10 attack=5 release=80
makeup=15dB`, `alimiter limit=0.8 attack=2 release=40 level=0` (rest of the
§6.2 graph unchanged):

| Corpus | Before (v1) | After (xmid) | TP max | In −16±1 |
|---|---|---|---|---|
| S1b 30 clips | median −20.06 (−21.29…−18.15) | median **−15.90** (−16.66…−15.02) | −1.56 | **30/30** |
| P3 texts (offline xmid) | −22.08…−18.49 | median −16.61 (−16.96…−15.70) | −1.87 | **6/6** |
| P3 texts (production persistent pipe) | same raws | −16.96…−15.75 | ≤ −1.84 | **6/6** |

An intermediate candidate (x3: thr −26/makeup 14) also passed S1b 30/30 but
missed on 2/6 natural multi-sentence texts (−17.27, −17.33); xmid passed
both corpora, so xmid ships as `tars_dsp.toml` **v3**. Production vs offline
on the same raw differ by ≤0.08 LUFS (clip 0: −17.27 prod vs −17.19 offline
at x3 settings) — the persistent pipe is faithful to the offline graph.
Playback gain is capped at 1.0 in code (gain > 1.0 refused); all loudness
is made inside the chain.

## 2. Synthesis latency / RTF / RSS (production path, warm)

Warm-up (voice load + ack synthesis): **1.03 s**. RSS after warm
**166 MB**, after synthesising 6 clips **376 MB** (voice + ONNX runtime +
persistent ffmpeg pipe; unit `MemoryMax=1G` has headroom).

| Clip | Audio | First frame | Total synth | RTF |
|---|---|---|---|---|
| 0 (16 words, 3 sentences) | 9.52 s | 0.208 s | 1.103 s | 0.116 |
| 1 | 8.01 s | 0.281 s | 0.884 s | 0.110 |
| 2 | 9.58 s | 0.219 s | 1.076 s | 0.112 |
| 3 "Go ahead." | 2.12 s | 0.166 s | 0.202 s | 0.095 |
| 4 "Yes?" | 1.88 s | 0.127 s | 0.169 s | 0.090 |
| 5 (long) | 14.63 s | 0.386 s | 1.633 s | 0.112 |

Clause-1 inference alone: 0.10–0.31 s (12-word cap holds). RTF ≈ **0.09–0.12**
matches S1b's 0.12–0.14 estimate. First frame includes clause-1 inference +
DSP pipe + framing.

**ffmpeg pipe buffering (measured, fixed):** with default probesize, ffmpeg
emits *nothing* from `pipe:0` until ~5 s of input accumulates (identity
`anull` graph included) — that would destroy first-clause latency.
`-probesize 32768 -analyzeduration 0` before `-i` gives first output in
~0.09 s with stdin held open. Shipped in `FfmpegDspChain`; caught by the Pi
suite (laptop skipped it).

## 3. Cached ack clip — ≤80 ms

The ack ("Yes?") is synthesised once through the full chain and cached to
`ack.wav`; it is now **head/tail trimmed** at cache time (Piper clips carry
~230 ms of leading near-silence, S1b — untrimmed that alone blows the
budget). Trimmed clip: first sample >0.01 at **22.1 ms** into the clip.
Sink-monitor delivery latency (calibration-tone-anchored `pw-record` of
`echo_cancel_sink`, two runs): **−5 ms / −2 ms** relative (xcorr; method
uncertainty ~±15 ms, monitor is digital pre-speaker, DAC/USB-ring extra
unmeasured). First voiced sample at the sink ≈ **25–35 ms ≤ 80 ms** ✓.
Warm-backend `play_ack()` performs zero synthesis (engine call-count
asserted in the unit tests and in this run).

## 4. Abort tail — honestly NOT demonstrated

Process side: `controller.cancel()` returned in **1.2–7 ms** across runs
(generation bump + `pw-play` terminate; in-flight clause discarded by the
before/after-inference generation checks, unit-tested). One
`PwPlayBackend.abort()` took **2.0 s**: `pw-play` did not die on SIGTERM
within the 2 s wait and the SIGKILL path fired — recorded as-is.

Sink side: **no valid ≤200 ms measurement was obtained.** Five playback
attempts (`p3_play*.py`, `p3_abort.py`, `p3_tail.py`) through
`echo_cancel_sink` were compromised by environment delivery flakiness that
appeared between the first (cap2: full-scale tone+ack) and later runs:
attenuation to ×0.06 with 13 ms blips, bursty/fragmented speech delivery,
and a ~0.9 s write→monitor pipeline delay (continuous-tone run) that
swamps the abort instant. Aborts repeatedly landed in inter-clause
synthesis gaps (computed tails negative). Direct-to-`alsa_output` playback
was full-scale throughout, so the sink→speaker path state (WirePlumber
echo-cancel strain), not the TTS code, is the variable. A WirePlumber
restart did not durably restore it.

Conclusion: the ≤200 ms abort slice is **not demonstrated** by this
harness. By construction the tail is bounded by pw-play's internal buffer
plus the sink queue (the SIGTERM→SIGKILL worst case above is the
exception, and it is in the abort path, so it must be fixed or bounded in
P6), but that is an argument, not a measurement. P6 needs the
persistent-stream harness S1b already called for (its per-clip
`pw-play` had the same class of caveat) before barge-in/abort budgets are
claimed. Barge-in ships OFF regardless (0b failed).

## 5. What shipped (TARS-OS commits)

- `6392596` Part 1: `segment_clauses` (clause-1 cap 6–12 words preferring
  clause punctuation, then sentence boundaries) + `models/tars_dsp.toml`.
- `da9339d` Part 2: `TtsProvider`/`TtsStream` (STT-mirrored registry,
  unknown name/language refused at config load), warm `PiperEngine`
  (Piper imported only there), persistent `FfmpegDspChain`, generation
  cancel before/after inference, cached ack, `TtsController`.
- `af14df6` Part 3: `PwPlayBackend` (persistent `pw-play` →
  `echo_cancel_sink`, abort = terminate/flush), stdin harness +
  `--say`/`--ack` CLI, `tars-tts.service`, `piper-tts==1.9.1` optional
  extra, GPL boundary in `THIRD-PARTY.md`/`docs/deployment.md`.
- `da403ec` Fix: ffmpeg `-probesize` streaming (see §2).
- `0c6c238` Fix: xmid loudness (v3), ack trim, `pw-play` link polling
  (audio written before the stream links can be lost — measured).

GPL decision exercised: **same venv, separate process/unit** — isolation
is by process (own systemd unit, Piper imported only in `tarsos.tts`),
not by venv; rationale in `THIRD-PARTY.md`. Voice deploy step mirrors the
STT model (not in git, sha256 fail-closed).

## 6. Open / thin

- Abort tail at the sink: unmeasured (see §4); pw-play SIGTERM ignore
  (2 s) needs a bound/fix.
- Echo-cancel sink delivery flakiness observed (attenuation/burstiness)
  — mechanism unidentified; suspect WirePlumber echo-cancel state after
  repeated stream terminations. P6 persistent-stream harness.
- Loudness via heavy compression: pumping is this-target's cost; if the
  owner prefers the gentler chain, restate target to ≈−18.5 LUFS.
- Sentence splitter is naive (abbreviations like "Dr." split) — clips
  remain valid speech; revisit only if it audibly hurts.
- P5 plug point: `TtsController.say/cancel/abort/play_ack` behind the
  future bus channel; no domain/reducer changes were made.
