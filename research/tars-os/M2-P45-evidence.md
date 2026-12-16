# M2 P4.5 evidence — speaker verification (CAM++), decoupled GateResult

Branch `main` @ `4e785dc` on top of `e1387b9` (P1–P5a approved &
deployed). **Not deployed** to `~/TARS-OS`: robot evidence ran in the
test copy `~/tars-os-test` (model file scp'd there only). Live robot
still runs the P5a code with UNKNOWN verdicts.

Suites: laptop **993 passed / 3 skipped** (baseline 965/2; +28 tests,
the extra skip is the real-model smoke), Pi **996 passed** (baseline
967; real-model smoke runs there), mypy strict clean (19 files), ruff
clean. Bounded runs throughout (`perl alarm` / remote `timeout`).

Commits (TARS-OS, one per part): `4f99b7e` embedder provider ·
`76ef070` anchor embedding + verdict + decoupled GateResult ·
`4e785dc` calibrated thresholds · this file.

## The live defect this fixes

Verified on the robot 2026-12-15: after a ≥1.2 s-voiced question,
`AnchorSet` sets `ever_enrolled=True`; with `speaker_verdict=UNKNOWN`
rule (a) can never fire and rule (b) is barred → every follow-up
without a new wake/tap silently rejected (`FOLLOW_UP → LISTENING →
GATING → IDLE`). Regression test:
`test_followup_match_accepted_via_rule_a` (real reducer, fake
embedder/STT) fails on the pre-fix behaviour by construction — the
acceptance arrives via rule (a) with a confident MATCH, no pending
question armed.

## 1. Model + licence

`3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx` from the
k2-fsa/sherpa-onnx `speaker-recongition-models` release (3D-Speaker
CAM++, 512-dim). Licence verified 2026-12-15: upstream
`alibaba-damo-academy/3D-Speaker` LICENSE is **Apache-2.0** (fetched
and read). Size 28 MB (29 MB on disk), sha256
`98daf9bcf1c8abf3db374fec4c27a5eda7c58705bb3f180d057b085a72a88bb5`,
pinned in `models/campplus-en.sha256` (test-synced with the constant),
deployed per `docs/deployment.md` into `models/campplus-en/`
(NOT committed; env `TARS_SPK_MODEL_DIR` / `TARS_MODELS_DIR/campplus-en`
resolve like the whisper model). sha256 verified on the Pi after scp
(`sha256sum -c → OK`). Recorded in `THIRD-PARTY.md`. No CC-BY-NC (D5).

Runtime: `sherpa_onnx` 2.0.4 (already pinned) `SpeakerEmbeddingExtractor`
— `create_stream → accept_waveform(16000, x) → input_finished →
compute`. intra-op pinned to 1 (design §3.2). Load is fail-closed
(missing/sha mismatch → `RuntimeError` before the extractor exists);
`tars-audio.main()` catches it fail-soft like STT/wake: verdicts
UNKNOWN, capture/STT unaffected.

## 2. Calibration (on the Pi, production-trimmed spans)

Method: real Silero VAD frames + `trim_voiced_span` exactly as the
controller trims. Anchor embedding emulates production: trimmed
prefix up to the frame where cumulative voiced reaches 1200 ms.
Utterance embedding: full trimmed span. Only clips with voiced
≥1200 ms participate per side (as in production). Positives: owner
`session3` (s_*/w_*) vs `session4` (u_*) distinct recordings —
50 usable anchors (21 s3 + 29 s4 of 70 clips; most w_ wake clips are
too short to enrol). Negatives, **synthetic only — no second human
was available**: espeak-ng `en`/`en+f3`/`en+m7`, piper `tars`, piper
`joe` (supplementary run), and the spike's existing `tts_tars/neg`
clips. 4 shared sentences for the generated voices.

| pair set | n | min | p1 | p5 | median | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| POS cross-session (s3↔s4) | 1218 | 0.089 | 0.168 | 0.229 | 0.462 | 0.671 | 0.709 | 0.765 |
| POS within-session | 1232 | 0.169 | 0.310 | 0.398 | 0.625 | 0.746 | 0.776 | 0.835 |
| NEG espeak-en | 200 | −0.101 | −0.084 | −0.003 | 0.099 | 0.212 | 0.252 | 0.275 |
| NEG espeak-en+f3 | 200 | −0.089 | −0.058 | −0.009 | 0.089 | 0.250 | 0.299 | 0.331 |
| NEG espeak-en+m7 | 200 | −0.114 | −0.097 | −0.017 | 0.072 | 0.170 | 0.203 | 0.245 |
| NEG piper-tars | 200 | −0.193 | −0.182 | −0.146 | −0.051 | 0.057 | 0.074 | 0.094 |
| NEG piper-joe | 200 | — | — | — | 0.007 | 0.089 | 0.114 | 0.169 |
| NEG tts_tars_neg clips | 1000 | −0.230 | −0.164 | −0.134 | −0.043 | 0.060 | 0.109 | 0.193 |

Thresholds: **MATCH ≥ 0.30** (confident), **MISMATCH ≤ 0.10**
(confident), grey zone between → UNKNOWN/unconfident. Margins:
0.30 sits above the negative p99 (0.237; only the single espeak-f3
tail >0.30 crosses, <1% of that group) and below the cross-session
positive p25 (0.335) — ≈82% of cross-session positives match
confidently, ≈99% at within-session levels (the live case: anchor
and follow-up minutes apart, same room/mic — cross-session is the
pessimistic bound). MISMATCH=0.10 was set below the negative median
region deliberately: a false owner *veto* is the costly error
(it resurrects the live silent-reject, and it also defeats rule (c)),
while a stranger landing in the grey zone is still rejected —
UNKNOWN rejects at this gate anyway; confident MISMATCH only adds
the rule-(c) veto. False-veto rate at 0.10: <0.5% of cross-session
positives (min 0.089 is the sole sub-0.10 region).

Stated limitation: negatives are TTS voices over a clean channel.
A second human in the same room will likely sit *closer* to the
owner's distribution than espeak does; the 0.30 match bar (above
all but one synthetic tail value in 2000 pairs) is the protection,
and the grey zone absorbs the rest as UNKNOWN. Re-calibration with
a real second speaker is future work, not a silent assumption.

## 3. Anchor + verdict wiring (tars-audio)

- Enrolment: at the ≥1200 ms voiced crossing on a `CaptureAnchor`
  turn, the trimmed capture snapshot is embedded once and stored
  bound to the anchor version — from that turn's capture only
  (producer obligation). `AnchorSet` event unchanged (marker
  version/provenance exactly as P4); embedder failure → marker-only
  anchor, verdicts stay UNKNOWN. Embedding clears with the marker:
  session change, `CloseSession`, `RestartAudio`, capture fault.
- Verdict: at `StartTranscription` the trimmed snapshot is embedded
  and compared (cosine) to the stored anchor. Short utterances
  (<1200 ms voiced) are UNKNOWN *without embedding* (asserted in
  tests via call counts); missing model/anchor, embedder exceptions
  and dimension mismatches all degrade to UNKNOWN — never raise
  into effect handling.
- The enrolment turn's own GateResult compares the full utterance
  against the just-stored anchor (same speaker → MATCH expected);
  harmless because wake/tap turns bypass the gate in the reducer.

## 4. GateResult decoupled from Whisper (P4/P5a P3 finding)

`GateResult` is now built and returned **synchronously from
`_on_start_transcription`**, before the decode job is queued, with
`transcript=""` (reducer never adopts it, C1) and exact
`(turn_id, gate_attempt, session_id, epoch, boot_generation)`
provenance. Why not at `VadSilence`: `gate_attempt` only exists from
the resulting `StartTranscription` effect — computing the verdict
there from the same trimmed snapshot is the first moment all gate
evidence *and* its identity are in hand, and it covers the EOT-cap
path too (no VadSilence). The STT job is now decode-only.
Fail-soft paths unchanged: preflight failures (no provider/deadline)
still fail closed with no GateResult; no learned session suppresses
it (C5); a decode failure after start now arrives *after* an
already-emitted GateResult (reducer aborts on the failure as before).
Tests pin the ordering with a blocking fake STT: GateResult returns
while `finish()` is still blocked; `TranscriptReady` follows alone.

Cost note, measured: the verdict embed runs under the controller
lock inside `handle_effect`, so the capture thread waits for it at
utterance end (≤341 ms worst measured below; audio queues in the
backend, nothing is dropped). CAM++ embedding median 140.5 ms /
p95 326.9 ms per utterance on the Pi (1.2–6 s of audio) — at
utterance-end only, 0% idle.

## 5. Hardware e2e (Pi, injected audio, production path)

Production `AudioController` + real Silero + real sherpa whisper
(deployed model dir reused read-only) + real CAM++ + real reducer,
file audio pumped at 48 kHz (P4 §6 method), one real monotonic
clock driving both controller deadlines and reducer `now_ms`.

Run A — match: turn 1 tap, owner `session4/u_00` → `AnchorSet` v1,
GateResult MATCH (anchor active v1), transcript *"What is the
weather light tomorrow?"* → THINKING (bypass). Turn 2 follow-up,
owner `session3/s_01` (different recording) → GateResult **MATCH
confident, anchor v1, voiced 5888 ms, returned before
TranscriptReady** (*"remind me to call my sister on Thursday evening
about the birthday present."*) → **THINKING via rule (a)** — the
exact sequence that silently rejected live on 2026-12-15.

Run B — mismatch: same turn 1; turn 2 = piper-`tars` synthetic
(*"Hello Tars, could you turn on the lights please?"*) → GateResult
**MISMATCH confident**, voiced 2176 ms → **IDLE** (silent reject).

Gate latency (wall time inside `handle_effect(StartTranscription)`,
embed included): run A [115 ms turn 1, 341 ms turn 2], run B
[115 ms, 135 ms] — all well inside the 1200 ms gate deadline, on the
real clock. Event order both runs:
`… VadSilence → GateResult → TranscriptReady` (GateResult recorded
by the reducer before the transcript arrives; asserted).

RSS: bare subprocess 8.3 MB → 117.8 MB after embedder load
(sherpa lib + numpy + session in a process that had neither; in
tars-audio those libraries are already resident for whisper, so the
true marginal cost is the ~28 MB weights + session arena) → 126.5 MB
after embeds. E2E process `ru_maxrss` 602 MB after run A (whisper +
CAM++ + Silero in one process; whisper alone measured ~453 MB in P2) —
caveat: cumulative maxrss across both runs in one process (951 MB
after run B) reflects retained allocations, not steady-state sum.

## 6. Thin spots / deferred

- **Synthetic negatives only** (§2): no second human recorded. The
  match bar is set above the synthetic tail; a same-room second
  speaker remains the unmeasured case.
- Short follow-ups (<1.2 s voiced) stay UNKNOWN by design §4.3 —
  admitted only via rule (c). Unchanged residual risk, now with a
  working long-utterance path.
- Injected audio, not live acoustic: no owner-present live voice
  test (same limitation as P4 §3). Playback-through-speaker channel
  effects on embeddings are unmeasured.
- Embed under the controller lock (≤341 ms at utterance end):
  measured acceptable; an async embed would reopen the
  snapshot/provenance question for no measured gain.
- `main()` fail-soft verified by unit construction paths; a live
  deployed-process restart with the model missing is unmeasured
  (deploy step is the orchestrator's, with this milestone).
- Thresholds are constants in `tarsos.speaker`, not env-configurable;
  recalibration = edit + evidence, like the constants they replaced.

## 7. Scope discipline

Touched: `src/tarsos/speaker.py` (new), `src/tarsos/audio.py`
(anchor embedding, verdict, GateResult emission, main wiring),
`models/campplus-en.sha256`, `THIRD-PARTY.md`, `docs/deployment.md`,
tests (`test_speaker.py`, `test_audio_speaker.py` new;
`test_audio_p4.py`/`test_audio_stt.py` updated to the decoupled
ordering), this evidence file. **Untouched**: `reducer.py`,
`gate.py`, `domain.py`, `replay.py`, `applicability.py`, `core.py`
— the shipped gate rules already consume MATCH/MISMATCH/UNKNOWN;
no pure-gate change was needed.

## Round-1 fixes (2026-12-15, fixes 1-5 in TARS-OS; this section = fix 6)

Round-1 review (Hydrogen REJECTED on a verified P1, deepseek approved
with P2/P3 additions) of `4f99b7e..4e785dc`. Fixes 1-5 landed in
TARS-OS as one commit each on top of HEAD (P5b untouched):
`07dcd97` anchor window closed on StartThinking/EnterFollowUp ·
`8cdbff6` zero-norm -> UNKNOWN · `eb1f274` off-thread anchor embed ·
`47c441a` no embedder -> no AnchorSet · `610b9b3` main()/edge tests.
Fix 7 (hygiene/constants) follows in the same round; see its commit.

### Fix 6 measurement -- MemoryMax=1G headroom + 15 s embed latency

Question (round 1): earlier evidence reported `ru_maxrss 951 MB`
after Run B in one process without saying whether a second model set
was built or memory retained per turn; CAM++ <=341 ms was measured
only on 1.2-6 s clips. This run answers both in ONE process with ONE
`AudioController` holding ONE model set (Silero + whisper base.en +
CAM++), 11 sequential turns, `MALLOC_ARENA_MAX=2`, on the Pi.
Stimulus: owner clips `~/tars-spike/session4/u_*.wav` (48 kHz mono)
injected via `pump(block)` -- **injected audio, not the live
pw-record pipe** (pipe figures below are computed, not measured).

Exact command (Pi, test copy -- deployed `~/TARS-OS` untouched):

```bash
scp measure_p45.py 192.168.254.156:~/tars-os-test/
ssh 192.168.254.156 'cd ~/tars-os-test && timeout 900 env \
  MALLOC_ARENA_MAX=2 \
  TARS_STT_MODEL_DIR=$HOME/TARS-OS/models/sherpa-onnx-whisper-base.en \
  TARS_SPK_MODEL_DIR=$HOME/tars-os-test/models/campplus-en \
  .venv/bin/python measure_p45.py'
```

Output (verbatim):

```
clips: 30 (first=u_00.wav)
start            VmRSS=44.8MB VmHWM=44.8MB
models loaded    VmRSS=318.8MB VmHWM=376.7MB embedder_dim=512
15s span samples@16k=240000
embed15s_ms runs=[823.4, 819.8, 819.5] median=819.8 vec_norm=1.0000
pipe_budget_ms=341 (64KiB @48kHz f32 mono); embed15s_median_vs_budget=820ms (OVER)
turn  kind        voiced_ms verdict    handler_ms VmRSS_MB VmHWM_MB dropped
1     clip        1888      match      117.9      582.3    582.3    0 drained=['TranscriptReady']
2     clip        5152      match      322.3      640.8    640.8    0 drained=['TranscriptReady']
3     clip        2720      match      172.5      648.0    648.0    0 drained=['TranscriptReady']
4     clip        3520      match      272.0      647.4    647.4    0 drained=['TranscriptReady']
5     clip        4352      match      279.1      648.0    648.0    0 drained=['TranscriptReady']
6     15s         6048      match      678.6      720.1    720.1    16000 drained=['TranscriptReady']
7     clip        4288      match      444.9      724.7    724.7    0 drained=['TranscriptReady']
8     clip        2784      match      425.8      724.7    724.7    0 drained=['TranscriptReady']
9     clip        6080      match      577.0      733.9    733.9    0 drained=['TranscriptReady']
10    clip        4768      match      311.3      733.9    733.9    0 drained=['TranscriptReady']
11    clip        3648      match      296.2      735.7    735.7    0 drained=['TranscriptReady']
final            VmRSS=735.6MB VmHWM=735.6MB
```

Reading:

- **No per-turn leak; plateau, not growth.** VmHWM: 377 MB after
  model load -> 582 MB after turn 1 (first whisper+CAM++ work) ->
  ~648 MB turns 2-5 -> 720 MB after the 15 s turn 6 -> 725-736 MB
  turns 7-11. Steady-state plateau ~736 MB HWM in ONE model set:
  **264 MB (26%) under `MemoryMax=1G`**. The earlier 951 MB was
  cumulative `ru_maxrss` across two sequential workloads (Run A +
  Run B) in one process -- retained arenas, not a second model set
  and not per-turn growth. Verdicts: MATCH on all 11 turns
  (same-session clips). Turn 6 `dropped=16000` is the capture-cap
  front-drop (1.5 s pre-roll + 15 s speech = 16.5 s, which EQUALS the 264000-sample cap; the observed dropped=16000 comes from the extra 1 s of silence pumped before StartTranscription (17.5 s total)), already
  accounted in trim offsets -- expected, not a fault.
- **15 s embed latency: 820 ms median** (runs 823/820/820) for a
  full 15 s @16 kHz span -- **over the 64 KiB pw-record pipe budget**
  (64 KiB @ 48 kHz f32 mono = 16384 samples = 341 ms) by ~2.4x.
  Context, stated plainly: (a) the off-thread anchor embed (fix 3)
  removes the crossing-time stall this budget worried about;
  (b) the *verdict* embed at `StartTranscription` still runs under
  the controller lock on the effect thread -- 679 ms handler time
  on turn 6 (trimmed voiced span 6048 ms; VAD pauses in the clip
  mean the trimmed span is shorter than 15 s). On the live pipe,
  capture blocks queue in pw-record's stdout pipe while the lock is
  held; a >341 ms verdict embed can therefore fill the pipe on a
  long utterance. Injected-file runs cannot show this. **Thin
  spot, not solved here:** measure `_dropped_samples`/pipe underrun
  on a real-pipe wake turn with a >10 s utterance before live
  deployment; candidate fixes if drops appear are capping the
  verdict-embed span (recalibration needed) or a deferred
  GateResult (reopens the deadline proof). Do not assume (b) is
  free because it measured fine on 1.2-6 s clips.
- **Headroom judgement:** 736 MB plateau vs 1G cap is adequate for
  the current session set (Silero + whisper + CAM++) with one
  controller/model set per process -- do not build a second set.
  It is **thin for additions**: any further ONNX session in
  tars-audio (e.g. a second STT or an AEC model) must be measured
  against this plateau before landing, and the cap itself should
  not be raised silently (1G is also the units' protection). If a
  future session does not fit, share the existing sherpa runtime /
  trim threads rather than raising MemoryMax by default.

Measurement script (verbatim as run; also at
`~/tars-os-test/measure_p45.py` on the Pi during the run):

```python
"""M2 P4.5 round-1 Fix 6 measurement (Pi, single AudioController).

Env (set by caller):
  MALLOC_ARENA_MAX=2
  TARS_STT_MODEL_DIR=$HOME/TARS-OS/models/sherpa-onnx-whisper-base.en
  TARS_SPK_MODEL_DIR=$HOME/tars-os-test/models/campplus-en

Stimulus: owner clips ~/tars-spike/session4/u_*.wav (48 kHz mono).
One AudioController with real Silero VAD + real sherpa whisper STT +
real CAM++ embedder. >=10 sequential turns in one session; turn 6 is
a 15 s utterance (two clips concatenated, trimmed by the controller
capture cap). Blocks are injected via pump(block) -- injected audio,
NOT the live pw-record pipe (stated in evidence; pipe budget is
computed from the 15 s embed latency vs 64 KiB @ 48 kHz f32 = 341 ms).

Per turn: VmRSS/VmHWM from /proc/self/status after drain.
Plus: direct SpeakerEmbedder.embed latency on a 15 s @16 kHz span.
"""
from __future__ import annotations

import glob
import time
import wave
from pathlib import Path

import numpy as np

from tarsos.audio import (
    AudioController,
    EpochStore,
    SampleClockWriter,
    SileroVad,
    decimate_48k_to_16k,
)
from tarsos.domain import (
    CaptureAnchor,
    GateResult,
    Source,
    StartCapture,
    StartTranscription,
)
from tarsos.speaker import build_speaker_embedder
from tarsos.stt import build_stt_provider

BOOT = "3-0123456789abcdef0123456789abcdef"


class _DummyBackend:
    stream_prefix = None
    assert_link = False

    def open(self, source: str) -> None:
        pass

    def close(self) -> None:
        pass

    def read_block(self) -> np.ndarray | None:
        return None

    def is_alive(self) -> bool:
        return True


def rss() -> tuple[int, int]:
    out = {}
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith(("VmRSS:", "VmHWM:")):
            k, v = line.split(":", 1)
            out[k] = int(v.split()[0])
    return out["VmRSS"], out["VmHWM"]


def load48(path: str) -> np.ndarray:
    with wave.open(path) as wf:
        raw = wf.readframes(wf.getnframes())
    return np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0


def pump_blocks(ctrl: AudioController, samples48: np.ndarray) -> None:
    for i in range(0, len(samples48), 4800):
        block = samples48[i:i + 4800]
        if len(block) < 4800:
            block = np.pad(block, (0, 4800 - len(block)))
        ctrl.pump(block.copy())


def drain(ctrl: AudioController, timeout: float = 30.0) -> list:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        found = ctrl.drain_stt_events()
        if found:
            return found
        time.sleep(0.02)
    return []


def main() -> None:
    clips = sorted(glob.glob("/home/stefano/tars-spike/session4/u_*.wav"))
    print(f"clips: {len(clips)} (first={Path(clips[0]).name})", flush=True)
    r0 = rss()
    print(f"start            VmRSS={r0[0]/1024:.1f}MB VmHWM={r0[1]/1024:.1f}MB", flush=True)

    store = EpochStore(Path("/tmp/p45-measure-epoch"))
    clock = SampleClockWriter("tars-p45-measure-clock", store=store)
    vad = SileroVad()
    stt = build_stt_provider()
    stt.open("en", 16000).abort()  # warm load, as main() does
    embedder = build_speaker_embedder()
    r1 = rss()
    print(f"models loaded    VmRSS={r1[0]/1024:.1f}MB VmHWM={r1[1]/1024:.1f}MB "
          f"embedder_dim={embedder.dim}", flush=True)

    ctrl = AudioController(
        backend=_DummyBackend(), clock=clock,
        vad_probability=vad.probability, vad_reset=vad.reset,
        boot_generation_reader=lambda: BOOT,
        link_runner=lambda: "",
        source="ignored", stt_provider=stt, stt_language="en",
        speaker_embedder=embedder)

    # --- direct 15 s embed latency (16 kHz span) ---
    audio48 = np.concatenate([load48(clips[0]), load48(clips[1])])
    span15 = decimate_48k_to_16k(audio48[: 15 * 48000]).astype(np.float32)
    print(f"15s span samples@16k={span15.size}", flush=True)
    lat: list[float] = []
    for _ in range(3):
        t0 = time.monotonic()
        vec = embedder.embed(span15)
        lat.append((time.monotonic() - t0) * 1000)
    lat_ms = sorted(lat)
    print(f"embed15s_ms runs={[round(x,1) for x in lat]} "
          f"median={lat_ms[1]:.1f} vec_norm={float(np.linalg.norm(vec)):.4f}", flush=True)
    print(f"pipe_budget_ms=341 (64KiB @48kHz f32 mono); "
          f"embed15s_median_vs_budget={lat_ms[1]:.0f}ms "
          f"({'OVER' if lat_ms[1] > 341 else 'under'})", flush=True)

    silence = np.zeros(4800 * 10)
    print("turn  kind        voiced_ms verdict    handler_ms VmRSS_MB VmHWM_MB dropped", flush=True)
    for turn in range(1, 12):
        is15 = turn == 6
        samples = audio48[: 15 * 48000] if is15 else load48(clips[(turn - 1) % len(clips)])
        ctrl.handle_effect(StartCapture(
            turn_id=turn, seed_preroll=True,
            source=Source.TAP if turn == 1 else Source.FOLLOW_UP,
            session_id="measure"))
        if turn == 1:
            ctrl.handle_effect(CaptureAnchor(turn_id=turn, session_id="measure"))
        pump_blocks(ctrl, samples)
        pump_blocks(ctrl, silence)
        if turn == 1:
            # wait for the off-thread anchor embed to publish
            deadline = time.monotonic() + 10
            while ctrl._anchor_embedding is None and time.monotonic() < deadline:
                time.sleep(0.01)
        t0 = time.monotonic()
        out = ctrl.handle_effect(StartTranscription(
            turn_id=turn, gate_attempt=1, deadline_ms=9_999_999_999))
        handler_ms = (time.monotonic() - t0) * 1000
        gates = [e for e in out if isinstance(e, GateResult)]
        verdict = gates[0].speaker_verdict.value if gates else "NONE"
        voiced = gates[0].voiced_ms if gates else -1
        drained = drain(ctrl)
        r = rss()
        kind = "15s" if is15 else "clip"
        print(f"{turn:<5} {kind:<11} {voiced:<9} {verdict:<10} "
              f"{handler_ms:<10.1f} {r[0]/1024:<8.1f} {r[1]/1024:<8.1f} "
              f"{ctrl._dropped_samples} drained={[type(e).__name__ for e in drained]}",
              flush=True)
    ctrl.shutdown()
    clock.close()
    rf = rss()
    print(f"final            VmRSS={rf[0]/1024:.1f}MB VmHWM={rf[1]/1024:.1f}MB", flush=True)


if __name__ == "__main__":
    main()
```

### Fix 7 decision note (no code) -- threshold status

Recorded per round-1 fix 7, decision only:

- **0.30 (MATCH_THRESHOLD) is provisional, single-owner.** It was
  calibrated on the robot from the owner's clips (positives) against
  synthetic TTS voices (negatives) -- there is no second human in
  the calibration set. It must be re-measured before it is treated
  as a population threshold.
- **Rule (a) is therefore not (yet) an anti-bystander control.**
  A real second speaker in the same room will likely sit closer to
  the owner's embedding distribution than espeak/piper voices over a
  clean channel did; whether they land above 0.30 (false MATCH) or
  in the grey zone (UNKNOWN, still rejected, but only by the
  deadline/other rules) is unmeasured.
- **Follow-up evidence item, required before live deployment:**
  record a real second speaker in-room (same mic/AEC/room), repeat
  the calibration pairs (owner-vs-second-speaker negatives through
  the production trim), and re-derive MATCH/MISMATCH with the
  false-accept rate stated against that set. Until then rule (a)
  should be described exactly as above: owner-match acceptance on
  single-owner calibration, not bystander rejection.

### Round-1 verification (final, both platforms)

Fix 7 landed as `4e218a1` (TARS-OS). Full suites after all seven
fixes (bounded runs; Pi via `timeout`, rsync excluding
`models/sherpa-onnx-whisper-base.en` and `models/campplus-en`):

- Laptop: **1044 passed / 3 skipped** (baseline 1023/3; +21 tests),
  exit 0. mypy strict clean (19 files), ruff clean.
- Pi (SEQPACKET transport, real CAM++ smoke runs): **1047 passed /
  0 skipped** (baseline 1026; +21), exit 0. mypy strict clean
  (19 files), ruff clean.
- Deployed `~/TARS-OS` on the Pi untouched (verified: new code
  absent there); all Pi runs in `~/tars-os-test`.
