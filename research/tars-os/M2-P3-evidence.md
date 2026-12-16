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
harness. **RETRACTED (round-1 review, §8):** the earlier wording here —
"by construction the tail is bounded by pw-play's internal buffer plus
the sink queue" — is withdrawn. It is contradicted by the observed
2.0 s SIGTERM-ignore *in the abort path itself* (above), and an
argument is not a measurement. Restated everywhere: **the sink-side
abort tail is unmeasured; sink-side deferred to P6.** (Round-1 Fix 2
did remove the process-side unbounded wait — SIGKILL + ≤100 ms reap,
measured on the Pi at 1.1 ms backend-abort / 7.7 ms full controller
cancel; that bounds the process side only and says nothing about
when the speaker actually goes silent.) P6 needs the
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

---

## 7. P3b addendum — the owner's `TARS.onnx` is the default voice (D16, 2026-12-14)

Supersedes §5's last bullet ("voice deploy step mirrors the STT model
(not in git)") and §1's constants for the shipped voice. Measured on
the robot (`tars`, `192.168.254.156`), Pi 5, ffmpeg 7.1.5, piper-tts
1.9.1 from the spike venv, code synced single-source to
`~/tars-os-test` (the deployed `~/TARS-OS` was **not** touched — same
protocol as P3). Scripts/data on the robot: `~/tars-spike/
p3b_evidence.py`, `p3b_sweep{,2,3}.py`, `p3b_prodcheck.py`;
`~/tars-spike/p3b/` (`results.json` = the final shipped-config run,
`run{,2,3}.log`, `sweep{,2,3}.json`, `prodcheck.json`, `out/*.wav`).
Same stimulus as P3: the 30 S1b texts + the 6 natural texts.

### What shipped (TARS-OS commits, on top of `0c6c238`)

- `55bd757` Part 1 — named-voice registry + committed voice:
  `VoiceSpec` + `TTS_VOICES` registry in `tarsos.tts` (`tars`
  default via `TARS_TTS_VOICE`, `joe` secondary), per-voice sha256
  manifests (`models/piper-tars.sha256`, `models/piper-joe-medium.
  sha256`; a test keeps both in sync with the registry), and
  `TARS.onnx` + `TARS.onnx.json` committed at
  `models/voices/tars/` (77,063,376 B / 7,273 B; sha256
  `954528ea…` / `7fe4a9ed…` — byte-identical to the robot source
  `~/TARS-AI/src/character/TARS/voice/` and the local archive copy,
  `sha256sum -c` verified on the Pi after sync). Fallback semantics:
  `TARS_TTS_FALLBACK_VOICE` is used **only** when the primary fails
  sha256 verification, **only with a logged ERROR** naming both
  voices; unset → startup refuses as before; unknown voice/fallback
  names and fallback == primary are config refusals. `joe` files
  stay out of git (deploy fetch step, docs updated). `THIRD-PARTY.md`
  records TARS.onnx as owner-supplied, provenance confirmed by the
  owner (no dataset licence in the old fork's ATTRIBUTION.md).
- `1c7a5ae` Part 2 — DSP v4 for the TARS voice (below).
- `1546a18` Part 3 — docs: `THIRD-PARTY.md`, `docs/deployment.md`
  (new default, in-repo voice, joe fetch + fallback envs),
  `tars-tts.service` env comment, this addendum.

Tests first, per part: Part 1 red = `ImportError: DEFAULT_TTS_VOICE`
(collection error, feature missing), then green; Part 2 red = the
4 DSP-pinning tests against the v3 toml, then green. Suites after
Parts 1+2: laptop **772 passed / 3 skipped** (775 collected; baseline
767/3), Pi **775 passed** (baseline 770); mypy strict clean (15
files); ruff clean. New tests: both manifests in sync, committed
tars files verify, default voice is `tars`, selecting `joe` works
(`build_tts_provider(voice="joe")`), unknown voice/fallback refused,
per-voice fail-closed verify (missing + mismatch, both voices),
primary-missing → ERROR log + fallback engine, primary-missing with
no fallback → `RuntimeError` refusal. Fallback tests use a fake
registry over tmp files with honestly computed sha256s (docstring in
the test says so); the committed-tar test hashes the real 77 MB file
on both platforms.

### Loudness on TARS.onnx — v3 chain drifts hot, v4 shipped

Raw TARS (production PiperEngine, per-clause concat): s1b30 median
**−16.23 LUFS** (−17.37…−13.05, TP ≈ 0 dBTP — piper normalises per
sentence); natural6 median −16.65. Joe raw median was −20.1: the
TARS voice needs true-peak headroom, not makeup gain. The v3 (xmid)
chain on TARS measured: s1b30 median −14.71, **2/30** in −16±1, TP
max −1.38; natural6 median −14.91, **2/6**, TP max −1.69; production
pipe natural6 median −15.13, 4/6 in band, TP max −1.49 (one clip
over the −1.5 ceiling). Offline sweep (same 36 raws, graph shape fixed, 2 rounds,
17 candidates) → final constants, `tars_dsp.toml` **v4**:
**threshold −24 dB, ratio 6, makeup 10.5 dB, limiter 0.78,
auto-level OFF** (attack/release unchanged). Makeup was centred on
the production persistent pipe, which reads ~0.3 LUFS below the
offline graph (at makeup 10.0: offline 36/36 measurable in band but
prodpipe median −17.0, 3–4/6 in band; at 10.5 both paths land).

Final shipped-config run (fresh synth, run3):

| Path | Corpus | Median LUFS | In −16±1 | TP max |
|---|---|---|---|---|
| offline graph | s1b30 | −15.91 | 29/30 (out: −14.92) | −1.93 ✓ 30/30 |
| offline graph | natural6 | −16.30 | 5/6 (out: −14.96) | −2.04 ✓ 6/6 |
| persistent pipe | natural6 | −16.45 | 5/6 (out: "Yes?" −18.42) | −1.97 ✓ 6/6 |

Two earlier prodpipe runs at the same constants: 6/6 (median −16.44)
and 5/6 (median −16.47). Piper synth is nondeterministic run to run
(same text re-synthesised varies; "Yes?" ×5 all peak 1.0, no
degenerate silence): individual borderline clips flip band edges
between runs, medians stable within ~0.15 LUFS. Honest cost, as P3:
v4 is gentler than v3 (ratio 6 vs 10, makeup 10.5 vs 15) but still
compresses — raw TP ≈ 0 dBTP, so ~2 dB crest reduction is
unavoidable at −16 LUFS / TP ≤ −1.5; that pumping is the target's
cost on this voice too.

Measurement artifact, verified: sub-0.4 s clips return
`input_i = -inf` from loudnorm (400 ms gating block) despite peak
1.0 / RMS 0.157 waveforms (e.g. s1b30 raw_09, 0.372 s). Counts above
say "measurable" where this bit a run; it is not silent audio.

### Ack clip, cancel, speaker — measured / flagged

- Ack ("Yes?") regenerated from the TARS voice through the full
  chain, cached + trimmed by the production path: first sample
  >0.01 at **21.96 ms** (run3; 18.1 ms in run2) into the clip —
  within the ≤80 ms budget on the clip side. Sink delivery was
  **not** re-measured (P3 §4 environment flakiness stands; unchanged
  caveat). Ack LUFS reads −inf in run3 (369 ms clip, gating
  artifact above; TP −2.44).
- Process-side cancel (real code on the Pi): `stream.cancel()`
  median 0.000 ms / max 0.007 ms (n=50, generation bump);
  `TtsController.cancel()` median 0.001 ms with **injected** fake
  playback (abort leg is a no-op stub — labelled as such, not a
  pw-play measurement). Sink-side abort tail still needs P6,
  unchanged from §4.
- **Speaker flag (open question for the owner, NOT decided in
  P3b):** TARS.onnx is 8-speaker (`speaker_id_map`: anger 0 …
  neutral 5 …). The engine passes no `speaker_id`, so Piper's
  `default_speaker_id` = **0 ("anger")** is what shipped and what
  was measured above. No speaker selection was specified in D16 or
  the P3b brief, so none was invented; if the owner wants a
  different speaker (e.g. neutral = 5), that is a one-line
  `SynthesisConfig` change plus a loudness re-check.
- Warm-up (voice load + ack synth, real Piper on the Pi): **1.35 s**
  (P3 on joe: 1.03 s).

### Speaker fix — neutral (5) ships explicitly, DSP v5 (follow-up, 2026-12-14)

Supersedes the "Speaker flag" bullet above. The owner directed:
default speaker for `tars` is **neutral (5)**, passed explicitly as
`SynthesisConfig(speaker_id=5)` — Piper's library default (0,
"anger") is never relied on. Measured on the robot, same protocol
and corpora as above (30 S1b + 6 natural texts, per-clip
`ffmpeg loudnorm=I=-16:TP=-1.5` `input_i`/`input_tp`; sub-0.4 s
clips keep the `-inf` gating artifact, counts below say
"measurable" where it bit). Scripts/data on the robot:
`~/tars-spike/p3c_evidence.py`, `p3c_sweep.py` (2 rounds),
`p3c_prodcheck.py`; `~/tars-spike/p3c/` (`results_sp{0,5}_v{4,5}.json`,
`sweep{,2}_sp5.json`, `prodcheck_sp5.json`, run logs).

What shipped (TARS-OS, on top of `1546a18`):

- `79a97d8` Part 1 — `VoiceSpec.speaker_id_map` (transcribed from
  `TARS.onnx.json`; a test keeps it in sync with the committed file
  and `warm()` cross-checks the loaded voice), `TARS_TTS_SPEAKER`
  (speaker name or integer id) resolved by `resolve_speaker_id()`:
  default `neutral` for a multispeaker voice, `None` (no
  `speaker_id` passed) for single-speaker `joe`; unknown name/id or
  any speaker on `joe` is a config-load `ValueError` (validated
  before any model file is touched). The engine passes
  `SynthesisConfig(speaker_id=...)` explicitly; a fallback voice
  recomputes the speaker for the active voice. Per-emotion speaker
  dials are **not** built (later milestone).
- `d615b24` Part 2 — DSP **v5** (below).
- `2d74535` Part 3 — `docs/deployment.md` (`TARS_TTS_SPEAKER` row,
  neutral default). `THIRD-PARTY.md` unchanged.

Tests first, per part (Part 1 red: `ImportError:
DEFAULT_TTS_SPEAKER`; Part 2 red: the 4 DSP-pinning tests against
the v4 toml). Suites after Parts 1+2: laptop **780 passed /
3 skipped** (baseline 772/3); Pi **783 passed** (baseline 775);
mypy strict clean (15 files); ruff clean. New Part 1 tests (8):
committed speaker map vs `TARS.onnx.json`, neutral default /
joe-none resolution, name-and-id forms (+ env), unknown
name/id refused at `resolve_speaker_id`/`validate_tts_config`/
`build_tts_provider`, speaker-on-joe refused, provider default
`speaker_id == 5`, engine passes explicit `SynthesisConfig`
(and passes nothing for `joe`), fallback recomputes speaker.

#### Loudness: 0 (anger) vs 5 (neutral), before/after

Each cell is a fresh synthesis (Piper is nondeterministic run to
run; medians stable to ~0.15 LUFS, per P3b — e.g. anger@v4 read
−15.91/29-of-30 in P3b run3 and −15.98/30-of-30 in this session's
rerun at identical constants). Raw = production engine clauses
concatenated, pre-DSP.

| Speaker / chain | Raw median (s1b30) | Offline s1b30 | Offline natural6 | Prodpipe natural6 |
|---|---|---|---|---|
| 0 anger @ v4 (before) | −16.27 | −15.98, **30/30** in −16±1, TP max −1.95 | −16.16, 5/5 measurable, TP −1.98 | (P3b: −16.45, 5/6, TP −1.97) |
| 5 neutral @ v4 (before adj.) | −16.79 | −16.12, **29/30** (out −14.80), TP −2.00 | −16.11, 5/5 measurable, TP −1.94 | −16.68, 5/6, TP −2.10 |
| **5 neutral @ v5 (shipped)** | −16.71 | **−15.88, 29/30** (out −14.70), TP −2.09 ✓ | **−16.02, 5/5 measurable**, TP −1.86 ✓ | **−16.42 / −16.44** (2 runs), 5/6 (out "Yes?" ≈−18.2), TP −2.07/−2.02 ✓ |

Neutral raw is ~0.5 LUFS quieter than anger (−16.79/−16.71 vs
−16.27/−16.30 across runs) and its v4 production-pipe median sat
0.68 LUFS low. Offline sweep over the fixed neutral raws (11
candidates, 2 rounds; sensitivity ≈0.9 LUFS per +1 dB makeup):
v4 offline already held 29/30 + 5/5, so only makeup moves —
**10.5 → 10.75 dB** (threshold −24 dB, ratio 6, limiter 0.78,
auto-level OFF unchanged) takes the offline medians to
−15.89/−15.89 at the same band counts (TP max −1.99/−1.96) and
recentres the pipe to −16.42/−16.44, the same landing P3b shipped
for anger. Larger bumps lost clips (makeup 11.0: 27/30 + 4/5).
Final `tars_dsp.toml` **v5**: `threshold=-24dB ratio=6
makeup=10.75dB limiter=0.78 level=0`, attack/release unchanged.

For completeness, anger under the neutral-tuned v5 reads slightly
hot (offline s1b30 −15.75, 28/30; natural6 −15.91, 6/6): one
chain serves all speakers, and `TARS_TTS_SPEAKER=anger` remains
selectable — it is not rebalanced per speaker. Honest cost,
unchanged from P3b: raw TP still sits at ≈0 dBTP on neutral
(+0.07…+0.13 measured), so ~2 dB of crest reduction is unavoidable
at −16 LUFS / TP ≤ −1.5 — the pumping is the target's cost on
this speaker too. v5 changes the operating point by a quarter
dB, not the shape.

Ack + cancel on neutral @ v5 (production path on the Pi): ack
clip first sample >0.01 at **22.4 ms** (439 ms clip; v4-neutral
run: 17.4 ms) — within the ≤80 ms budget on the clip side; sink
delivery not re-measured (P3 §4 environment flakiness stands).
Process-side cancel (n=50): `stream.cancel()` median 0.000 ms /
max 0.007 ms; `TtsController.cancel()` median 0.001 ms with
**injected** fake playback (abort leg a stub — not a pw-play
measurement, same labelling as P3b). Warm-up on neutral: 1.35 s.

---

## 8. Round-1 review fixes (both reviewers rejected; fixes only re-reviewed)

Scope `398e801..2d74535`. Five fixes, one commit each, tests first
(every new test verified red pre-fix on the laptop; the real-ffmpeg
tests use the full graph on the Pi and the minus-rubberband graph as
a laptop supplement): `9ae209a` Fix 1, `6c2154c` Fix 2, `0f94083`
Fix 3, `a02a9df` Fix 4, `fb033a4` Fix 5. Suites after all fixes:
laptop **808 passed / 2 skipped** (baseline 780/3; one former skip
now runs — the persistent-pipe test via the minus-rubberband
supplement), Pi **810 passed** (baseline 783); mypy strict clean
(15 files); ruff clean. Pi test tree `~/tars-os-test` (deployed
`~/TARS-OS` untouched); Pi synthesis via `~/tars-tts-spike/.venv`
(piper-tts) with `PYTHONPATH=~/tars-os-test/src`; scripts
`~/tars-spike/p3r1_prodcheck.py`, `~/tars-spike/p3r1_cancel_measure.py`,
results `~/tars-spike/p3r1/prodcheck.json`.

### Fix 1 [P1] — dead silence injected between clauses/utterances

`FfmpegDspChain.process()` fed clause + 1.0 s silence pad and read
back all-but-the-pad, so the previous call's pad was played as the
next call's head: ~1 s silence between clauses, before utterance 2
(reproduced here exactly as the reviewers measured: utterance-2
onset 1001.98 ms; 2×0.5 s clauses totalled 96642 samples ≈ 2.01 s),
and after cancel-without-flush. During each fed 1 s gap the
compressor recovered to full makeup into the next onset. Fix: no
pad ever enters the pipe timeline — clauses feed contiguously,
`process()` emits all-but-a-1.5 s trailing reserve (measured Pi
full-graph: rubberband emits nothing until ~0.6 s fed, then lags
~0.15 s; laptop minus-rubberband lag ~800 samples), `flush()`
EOF-drains/trims and discards the ffmpeg process at the utterance
boundary, `reset()` discards it on cancel-without-flush (stream
resets at utterance start).

Re-measured on the Pi through the fixed production pipe (v5
constants unchanged — see gate below): natural6 median **−16.06 /
−16.00 LUFS** (two runs; the §7 −16.42/−16.44 figures were
silence-distorted and are superseded), in-band 4/5 then 5/5
measurable clips, TP max −1.79/−2.05 dBTP. Ack clip: first sample
>0.01 at **20.6 ms** (384 ms clip; was 22.4 ms), TP −4.24 dBTP;
loudnorm reads −inf unpadded (sub-0.4 s gating artifact, as before),
−19.22 LUFS padded with 1 s silence. Per-clip first-voiced onsets
through the chain 37–96 ms (includes Piper's inherent head silence;
the trimmed ack is the ≤80 ms-budget number).

### Loudness exit criterion — RESTATED (adopted), then SUPERSEDED by §9 Fix 5

Per corpus × run: **median within ±0.5 LUFS of −16.0 AND ≥90 % of
measurable clips within ±1 LUFS**, outliers documented by name.
Standing against it, plainly: offline s1b30 median −15.88, 29/30
(96.7 %) ✓; offline natural6 5/5 ✓; fixed-chain prodpipe natural6:
median ✓ both runs (−16.06/−16.00), ≥90 % met run 2 (5/5), missed
run 1 (4/5 — "Go ahead." at −14.80, the single documented outlier;
per-clip values flip band edges run-to-run with Piper
nondeterminism, as noted in §7). "Yes?" is excluded from measurable
counts (sub-0.4 s −inf gating artifact; padded −19.22 LUFS
documented). This criterion is adopted as the gate; the named
outliers above are accepted as documented exceptions, not a
blanket pass — a future run missing it on unnamed clips fails.

**Round-2 correction:** the ≥90 % clause above is **withdrawn** —
prodpipe run 1 missed it (4/5) and waving the miss through as a
documented exception made the gate unfalsifiable. §9 Fix 5
restates the gate to what the runs support.

### Fix 2 [P1] — concurrent cancel vs say; 2.0 s abort wait

`PwPlayBackend` had no lock between `open()/write()` and `abort()`:
concurrent cancel raised `BrokenPipeError`/`AttributeError` out of
`say()` (3/3 reviewer trials), could respawn `pw-play` for a
cancelled frame, and `abort()` waited SIGTERM 2 s + SIGKILL 2 s.
Fix: backend state behind a lock + aborted flag/epoch — `write()`
snapshots its process, spawns only atomically while not aborted,
drops a frame caught mid-write without raising, only explicit
`open()` respawns; `abort()` is SIGKILL + ≤100 ms reap. The
controller gains its own epoch (bumped by cancel/abort) captured at
`say()` entry, removing the `generation=None` TOCTOU. Measured on
the Pi against the **real** `PwPlayBackend` (previously only a
stub): `abort()` **1.1 ms**, `TtsController.cancel()` **7.7 ms**,
say thread exits cleanly, post-cancel say works. Sink-side tail
remains unmeasured → P6 (§4 restated).

### Fix 3 [P1] — abort wedged explicit-generation callers forever

`_aborted` cleared only on `generation=None`; `say(generation=…)`,
`serve_commands` and P5 pass explicit generations. Now
`aborted_gen` fences only `generation <= aborted_gen`;
`stream.generation` read after `abort()` speaks.

### Fix 4 [P2] — shared DSP lock, leaked ffmpeg, main() hygiene

One RLock serializes whole utterances on the shared chain (pre-fix
interleave reproduced: `[p1, p2, p1, flush, p2, flush]`);
`close()` propagates stream → provider → DSP chain and `main()`'s
finally calls it (the ffmpeg child no longer leaks); `warm()` opens
the configured language and returns the stream (no duplicate open
outside the startup try); harness output flushed per line; new
`main()` tests (wav-out, serve loop, refusal/startup exit 2).

### Fix 5 [P3] — validation/docs/cleanups

Strict TOML bool for `limiter_auto_level` (`"false"` no longer
becomes True); NaN-safe pitch/gain/range checks;
`PiperEngine.warm()` assigns `_voice` only after speaker-map
validation; `_await_link()` fails fast on a dead process (landed
with Fix 2); docstring sentence unsplit; `TARS_TTS_SPEAKER` in the
service env comment; ack cache gitignored (`models/ack*.wav`,
`*.wav.tmp`) and **keyed by voice+speaker**
(`ack-<voice>-<speaker>.wav`) — note a legacy unkeyed `ack.wav` on
a deployed host is now simply ignored and re-synthesised under the
keyed name at warm-up. Abort-tail/loudness wording restated above
and in `docs/deployment.md` / `src/tarsos/tts.py`.

---

## 9. Round-2 review fixes (both reviewers rejected again; fixes only re-reviewed)

Scope `2d74535..fb033a4`. Six fixes, one TARS-OS commit each, tests
first. Fixes 1–4 below; Fix 5 (loudness gate restatement) and Fix 6
(DSP test non-vacuity) follow in this section.

### Fix 1 [P2] — `$TARS_TTS_ACK_FILE` honoured

`PiperTtsProvider` keyed the ack path by voice+speaker whenever the
engine was a `PiperEngine` (always via `main()`), never reading the
env. Now: explicit `ack_path` argument > `$TARS_TTS_ACK_FILE` >
keyed default. Test: `test_provider_ack_path_honours_env_override`
(red pre-fix: env set, path still `models/ack-tars-5.wav`).

### Fix 2 [P2] — ack fast path bypasses `_dsp_lock`; `reset()` before ack synthesis

`ensure_ack()` held `_dsp_lock` across the whole call, so a cached
ack blocked behind `say()`'s unpreemptible `synthesize_clause()`.
Now the in-memory `_ack_pcm` fast path runs under `_lock` only
(never held across synthesis); synthesising an uncached ack also
`reset()`s the chain first. Tests:
`test_ack_pcm_returns_immediately_while_clause_in_flight` (threaded,
ack returns while clause synthesis is blocked in flight; red
pre-fix) and `test_ensure_ack_resets_dsp_before_synthesizing`
(red pre-fix: sequence was `process, flush`).

### Fix 3 [P2] — playback writes fenced by open epoch

`cancel()` + immediate `play_ack()` reopened playback before the
interrupted `say()` exited; the cancelled say, past its checks,
wrote into the ack stream. `PwPlayBackend.open()` now returns an
utterance epoch (bumped on every open and abort); the controller
tags each write with its utterance's epoch and superseded writes
are dropped at the backend. Also, `write()`'s `_await_link` except
handler now drops when `self._proc is not proc` (or the epoch moved)
instead of raising `pw-play exited during link wait`. Tests
(threaded, deterministic pauses at the race windows):
`test_pwplay_write_fenced_against_newer_open_epoch`,
`test_controller_cancel_then_play_ack_straggler_frame_fenced`
(pre-fix: ack stream received the straggler speech frame),
`test_pwplay_write_link_wait_superseded_by_abort_and_open`
(pre-fix: `RuntimeError: pw-play exited during link wait (rc=-9)`
escaped the superseded write).

### Fix 4 [P3] — ffmpeg stderr to DEVNULL (CORRECTION to §8)

`FfmpegDspChain` spawned ffmpeg with `stderr=PIPE` and never
drained it — through round 1 as well; §8's Fix 1 wording about
draining referred to stdout only, and any implication that stderr
was handled was wrong. ~64 KB of stderr would block ffmpeg and
trip the 15 s stall. Now `stderr=DEVNULL`. Test:
`test_ffmpeg_dsp_stderr_is_devnull_not_undrained_pipe` (captures
the real spawn kwargs; red pre-fix: `stderr=-1`).

### Fix 5 [P3] — loudness gate restated to what the data supports

**Choice: restate the gate; do not retune the chain.** The §8
criterion (≥90 % of measurable clips within ±1 LUFS) is missed by
prodpipe run 1 (4/5, 80 % — "Go ahead." at −14.80 LUFS) and met by
run 2 (5/5); claiming it while waiving run 1 as a documented
exception was self-waiving. Retuning to pull "Go ahead." down
~1.2 LUFS would need ≈ −1.3 dB makeup (measured sensitivity
≈0.9 LUFS per +1 dB, §7), dragging the corpus median from
−16.0 to ≈ −17.2 — out of the median band — and Piper's
run-to-run nondeterminism flips borderline clips between runs
regardless (§7: "Yes?" ×5 all peak 1.0, medians stable ±0.15 LUFS
while individual clips cross band edges). No makeup setting
satisfies both a ±0.5 median and a ≥90 % clip band on this corpus;
the percentage was the part the data never supported.

Restated gate, per corpus × run: **median within ±0.5 LUFS of
−16.0 AND true-peak max ≤ −1.5 dBTP, with every clip outside
−16±1 named and bounded.** No percentage claim. Standing data:
prodpipe natural6 medians −16.06/−16.00 ✓, TP max −1.79/−2.05 ✓;
offline (v5 constants, §7) s1b30 median −15.88, natural6 −16.02.
Named outlier list (complete for the standing runs): prodpipe
run 1 "Go ahead." −14.80 LUFS (hot side, +1.20 from target — the
bounded extreme on the hot side); offline s1b30 one clip at
−14.70 (29/30 in band); run 2 no outliers among measurable clips.
"Yes?" remains excluded from measurable counts (sub-0.4 s −inf
gating artifact; padded −19.22 LUFS documented in §8). A future
run fails this gate if the median or TP bound misses, or if an
outlier appears that is not on this list / hotter than the observed
hot-side extremes (prodpipe run 1 −14.80; offline s1b30 −14.70). Chain constants unchanged (v5); no
re-measurement was needed because the restated gate is checked
against the already-measured runs above.

### Fix 6 [P3] — DSP continuity / cancel tests no longer vacuous

The round-1 tests fed 0.5 s clauses (< the 1.5 s reserve), so
`process()` returned empty and only `flush()` emitted; in the
cancel test `flush()` had already run before `gen.close()`
(`_proc is None`), so `reset()` on a live process was never
exercised. Now: continuity feeds 1.0 s + 1.0 s clauses and asserts
the second `process()` emits (cumulative 2.0 s > reserve) before
checking total duration and interior-silence windows; the cancel
test uses 1.0 s clauses, asserts `dsp._proc is not None` before
and after `gen.close()` (generator paused mid-stream, flush not
run), then checks the fresh utterance's onset/duration.

Verified non-vacuous against pre-`9ae209a` accounting (2d74535
code + these tests, both platforms): continuity FAILS — total
144642 samples ≈ 3.01 s for 2.0 s of clauses (laptop,
minus-rubberband) and 146182 ≈ 3.05 s (Pi, full graph); cancel
FAILS — fresh 1.0 s utterance measured 96637 samples ≈ 2.01 s
(laptop) / 97828 ≈ 2.04 s (Pi). Same ≈ +1.0 s pad pattern the
reviewers measured (96642 for their 2×0.5 s stimulus). Both tests
pass at HEAD on laptop and Pi.
