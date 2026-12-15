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
