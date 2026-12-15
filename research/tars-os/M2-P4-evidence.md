# M2 P4 evidence — armed wake word, GateResult, anchor handshake, endpoint provider

Branch `main` @ `98cf58b` (+ docs commit following this file) on top of
`d4f09d6` (P1–P3 approved). Robot: Pi 5, `~/TARS-OS` deployed checkout
(single rsync target, whisper model dir excluded), `tars-audio` restarted
on the new code (epoch 4 → 5, log: "tars-audio wake spotter ready:
…/models/wake-tars.npz", "capture open at startup").

Suites: laptop **875 passed / 2 skipped** (baseline 815/2), Pi
**877 passed** (baseline 817; the 2 laptop skips are SEQPACKET-only bus
tests), mypy strict clean (16 files), ruff clean. Bounded runs
throughout (`perl alarm` locally, `timeout` on the Pi).

Commits (one per scope part):
`4c7ca22` wake spotter + artifact · `5636a35` armed window ·
`d422423` GateResult · `3c00585` anchor handshake ·
`98cf58b` endpoint provider · docs/deploy + this file.

## 1. Wake detector (S5 port) — re-verified on the Pi

`src/tarsos/wake.py` `OwnerSpotter`: normalised temporal template over
32-band log-mel, 11 durations (480–880 ms), two word-region logistic
classifiers both passing on one alignment, two consecutive 10 ms steps,
1 s cooldown — the S5 prototype's semantics, plus an incremental
`push()` for the live stream. Shipped artifact `models/wake-tars.npz`
is byte-identical to the S5 `spot.npz` on the robot and in the spike
archive (sha256 `5ddbe0cf…`, 44 732 B, manifest
`models/wake-tars.sha256`); **the committed artifact is the primary
path** (`$TARS_WAKE_MODEL` / `$TARS_WAKE_MODEL_SHA256` override, fail
closed on mismatch). The enrollment CLI is secondary (see below).

Re-verification with the ported code, stimulus = robot
`~/tars-spike/session3/w_00..w_29.wav` (full clips) and the 39 pilot
confuser WAVs (stimulus files copied laptop→Pi `/tmp`, executed on the
Pi), matching S5 exactly:

| check | result |
|---|---|
| held-out owner clips w_24–w_29 | **6/6** (hits 2.33–2.59 s, as S5) |
| reversed word order over all 30 | **0/30** |
| phonetic confusers | **0/39** |
| streaming `push()` over concatenated 30 clips (118.3 s) | 30 hits, wall 5.76 s, **RTF 0.049**, max RSS 120.7 MB |
| offline `events()` batch, same audio | wall 0.35 s, **RTF 0.0030** (≈330× realtime; S5 measured 122×), max RSS 120.4 MB |

The streaming path is ~16× slower than the batch path (per-frame
Python loop) but runs **only inside the 3 s armed window**, so the
absolute cost is what matters — next section.

Repo tests pin the fixtures + transforms: 6 held-out trimmed clips
fire once each (streaming == offline), reversed words / reversed
waveform 0/6, seeded noise 0.

## 2. CPU/RSS through the production loop (Pi, injected)

`AudioController.pump` at 48 kHz (decimation + ring + sample clock +
armed spotter, fake backend, real Silero loaded but not capturing),
59.2 s of pooled session3 audio pumped in 100 ms blocks, re-arming
whenever the spotter disarmed (16 arms, 15 wakes = one per clip):

| run | wall | user CPU | RTF | max RSS |
|---|---:|---:|---:|---:|
| baseline (no spotter) | 1.03 s | 1.19 s | 0.0173 | 163.5 MB |
| with armed spotter | 2.48 s | 2.47 s | 0.0420 | 189.2 MB |

Marginal spotter cost ≈ **2.5 % of one core at realtime** while armed
(3 s windows only) and ≈ +26 MB RSS in a bare subprocess (mostly the
extra SciPy submodules; the deployed process already imports SciPy for
decimation). Armed latency on w_24 through the pump: phrase-end
(offline events) 2.43 s → `WakeDetected` emitted at the 2.50 s block
boundary (≤100 ms block quantization).

## 3. Armed window + WakeDetected

`Tap` → reducer `ArmTimer{name=ARM_EXPIRY, ms=3000, arm_id=1}` as a
broadcast effect → `tars-audio` learns `(arm_id, deadline)` from the
effect (the state file publishes no arm_id) and resets/feeds the
spotter **only while armed** (tests assert zero pushes unarmed). Hit →
`WakeDetected{turn_id=<last-known core turn>, arm_id=<exact arm>}`,
then disarm;
expiry disarms; a new Tap re-arms with a new arm_id. (Round-1 fix:
`turn_id` stamps the last-known turn adopted from
PlayAck/StartCapture effects — the earlier blocking state-file
read on the capture thread was dropped; the reducer's stale check
matches armed_until/arm_id only, so the contract is unchanged.)
Full sequence
tested through the real reducer:
`Tap → ATTENDING → ATTENDING_TIMEOUT → IDLE held-armed → “Hey TARS” →
WakeDetected → ATTENDING(wake) → AudioReady → LISTENING`, and a
stale-arm `WakeDetected` is dropped (C4).

**Bus-path check on the Pi** (in-process CoreLoop + `serve_audio` over
real SEQPACKET, `FileCaptureBackend` paced with the phrase, real
spotter): Tap → LISTENING(tap, turn 1) → **LISTENING(wake, turn 2)**
at t=1.72 s — the broadcast ArmTimer delivery and reducer acceptance
work over the real transport.

**Live acoustic attempts (honest negative):** two attempts on the
deployed robot — Tap over the bus, held-out phrase played through the
robot speaker to the raw ALSA output (bypassing the AEC reference, the
P2 method) at peak 0.9 and again at 0.22 (≈−12 dB). Both times the
speech reached the mic cleanly enough for Whisper (tap turn →
GATING → THINKING) but the spotter did **not** fire (0/2). Cause is
*inferred, not spectrally measured*: the owner-enrolled template was
trained on direct voice-to-mic recordings; loudspeaker playback
through the robot's own speaker/mic path is a different channel
(timbre/level/clipping at close range). A live human-voice wake is
**not** claimed — it needs the owner present. The deployed spotter
loading, arming, bus delivery and reducer acceptance are all verified
above; only the speaker-playback channel is unverified/rejected.

## 4. GateResult producer

On transcription success the STT worker drains
`GateResult` immediately before `TranscriptReady`, from the context
snapshotted at `StartTranscription`: `turn_id`, `gate_attempt` +
`deadline_ms` from the effect, `session_id` from `StartCapture`,
`epoch` from the sample clock, `boot_generation` from the state file,
`smart_turn_done` from the endpoint provider, `voiced_ms` from the VAD
frames, `anchor_active/anchor_version` from the anchor tracking,
`transcript` = the final text (reducer never adopts it, C1). **No
CAM++ in P4: `speaker_verdict=UNKNOWN`, `verdict_confident=False`.**
Failures emit no GateResult; a success with no learned session
suppresses it (provenance mandatory, C5). Cancel/teardown fences the
pair (generation-checked). Reducer drops GateResults with stale
session/epoch/attempt (tested end-to-end).

Known interaction (design, not a P4 defect): Whisper decode
(~1.3 s) usually lands after the 1200 ms gate deadline, so follow-up
decisions typically evaluate via the deadline path with unknown
verdicts; wake/tap turns bypass on the transcript. The GateResult is
still recorded when it beats the deadline.

## 5. CaptureAnchor / AnchorSet handshake

`CaptureAnchor{turn_id, session_id}` binds enrolment; at
`voiced_ms ≥ 1200` in that turn the controller emits
`AnchorSet{version, session_id, epoch}` once (positive, process-
monotonic version; marker only — no embedding exists without a
speaker model). `AnchorCleared` is emitted only on capture fault, before the
`AudioStall` (admittable: session/epoch still current; tested
through the reducer). Round-1 correction: on `CloseSession` /
`RestartAudio` the audio side now clears its tracking **silently,
with no event emitted** — the reducer's `_abort` nulls `session_id`
before those effects round-trip, so an audio-side `AnchorCleared`
there was always dropped as provenance-None (the reducer clears the
anchor itself). Stored anchor clears on close / new session / restart
(producer obligation); GateResult reports the same tracking. Short
turns and non-CaptureAnchor turns never enrol (tested); versions
monotonic across turns (tested 1 → 2).

End-to-end (reducer + controller, fake STT): tap turn with 1.4 s
voiced → `AnchorSet` accepted (`ever_enrolled`, `anchor_active`,
version 1) → that turn's GateResult reports `anchor_active=True,
anchor_version=1` with `voiced_ms ≥ 1200` (asserted in the test).

## 6. Pre-roll seeding A/B (exit criterion) — Pi, real Whisper

Injected file audio (session4 clips, 48 kHz) pumped through the
production controller + real Silero + real sherpa whisper `base.en`
on the Pi. Speech starts before `StartCapture`; A = `seed_preroll=true`,
B = `false`, same stimulus, boundary mid-first-word:

| clip (prompt) | A: seed=true transcript | B: seed=false transcript |
|---|---|---|
| `u_00` (“TARS, what is the weather like tomorrow?” speech 2.75–4.64 s, boundary 3.05 s) | `"What is the weather like tomorrow?"` | `"the weather light tomorrow."` |
| `u_23` (“Stop.” 2.82–3.07 s, boundary 2.90 s) | `"Stop."` | `"[buzzing]"` |

Seed keeps the first syllable(s) (“What is” present vs absent/garbled;
“Stop.” vs noise). Note the vocative “TARS” is absent from *both*
u_00 transcripts (Whisper on the trimmed buffer) — the A/B
discrimination is the preserved onset after it. `u_23` B also shows
`smart_turn_done=False, voiced_ms=0` (Silero never confirmed onset on
the partial word — correct fail-closed reporting).

Same runs verify §4/§5 on hardware-path code: event sequence
`SpeechStart, AnchorSet, VadSilence, GateResult, TranscriptReady`
(u_00, `smart_turn_done=True, voiced_ms=1952` seeded /
`1568` unseeded, `anchor_active=True v1`); u_23 short turn correctly
produces no AnchorSet. This is **injected** audio through Pi compute,
not a live acoustic capture.

## 7. Endpoint provider

`PauseRuleEndpointProvider` (600 ms, S3 decision) now sits behind the
`EndpointProvider` protocol (`feed`/`reset`/`complete`, the last
backing `smart_turn_done`); `EndpointDetector` remains as the legacy
alias. `$TARS_ENDPOINT_PROVIDER` selects by name; unknown names —
including the reserved `smart-turn` — are startup refusals in
`tars-audio.main()` before the sample clock is created (exit 2).
Smart Turn v3.2 is **not shipped in P4** (S3: 146 ms/check,
+69 MB, false-holds at +200 ms); the task made it optional-if-cheap.
Round-1 correction: `smart-turn` is a **reserved name,
startup-refused, and not registered — no provider object exists for
it**. The shipped `EndpointProvider.feed(probability)` protocol is
a per-frame VAD-probability consumer, whereas Smart Turn v3.2 is a
PCM-segment classifier (`is_complete(pcm, voiced_ms)`, design §1.4):
it cannot be registered behind this interface as-is — the protocol
must be **widened** first. It is not "a provider swap behind this
interface" (earlier wording here and in the module docstrings,
corrected). (Measured S3 numbers stand; no new Smart Turn
measurement was taken in P4.)

## 8. Enrollment CLI (secondary path, validated on held-out data)

`python -m tarsos.wake --enroll <pos-dir> [--negatives <dir>]`:
energy-segmented phrase bounds, template enrolment (template.py
formulas), jittered positive windows, random negative windows +
reversed-word distractors, class-balanced logistic training (NumPy
Adam, no sklearn), learned.py threshold calibration. On the Pi:
trained on `w_00..w_17` + negatives `s_00..s_04` in **3.2 s**, then
on held-out `w_24..w_29`: **6/6 fired** (same hit times as the shipped
artifact), reversed held-out **0/6**, confusers **0/39**. The shipped
committed artifact remains primary; this path exists for
re-enrollment.

## 9. Thin spots / deferred

- Live human-voice wake unverified (needs owner present); speaker
  playback through the robot's own speaker is rejected by the spotter
  (0/2, inferred channel mismatch). Injected/bus paths verified.
  **Deferred (not in P4 round-1 fixups):** live human-voice wake
  verification — needs the owner at the robot; the orchestrator runs it.
- **GateResult decoupling from Whisper decode deferred to the CAM++
  milestone:** GateResult currently always lands past the 1200 ms
  gate deadline (decode ~1.3 s); acceptable in P4 with the UNKNOWN
  verdict. Not addressed by the round-1 fixups.
- Streaming `push()` is ~16× slower than batch `events()` (still
  ≈2.5 % of one core while armed); optimisation deferred.
- Anchor is a marker (version+provenance), no speaker embedding until
  a CAM++-class model lands; `speaker_verdict` stays UNKNOWN.
- Smart Turn provider not implemented (reserved name, startup refusal).
- `voiced_ms` counts seeded pre-roll frames as part of the capture
  (by design — the seed is part of the utterance buffer).

## 10. Round-1 fixups (post-approval P2/P3 clear) — 2026-12-14

Both P4 reviewers approved `17c7cc5`. Fixup commits on TARS-OS `main`
(one per fix/bullet), tests first, **not deployed** (the earlier P4
`~/TARS-OS` sync was a protocol slip; orchestrator re-syncs and
restarts after this round):

- `f53240e` **Fix 1 [P2]** wake override digest: `OwnerSpotter` now
  compares the resolved path against the fixed built-in repo path
  (`builtin_wake_model_path()`), not `default_wake_model_path()`
  (which already reads `$TARS_WAKE_MODEL`). A re-enrolled override
  without `$TARS_WAKE_MODEL_SHA256` loads (operator-trusted path,
  per the module docstring); with the env var set it is checked.
  Reproduced pre-fix (`sha256 mismatch` on a differently-enrolled
  artifact); tests cover no-sha / correct-sha / wrong-sha + explicit path.
- `7218113` **Fix 2 [P2]** missing tests: `main()` endpoint refusal
  (`smart-turn`/unknown → exit 2, no epoch bump, no shm), `main()`
  fail-soft wake load (missing/corrupt → wake disabled, capture
  serves), `_enter_fault_locked` emits `[AnchorCleared, AudioStall]`,
  and an armed-wake + AnchorSet + GateResult scenario over the real
  bus transport in `test_audio_bus_integration.py` (SEQPACKET on Pi).
- `543c328` **Fix 3 [P3]** `RestartAudio` resets `self._wake_detector`.
- `841626f` **Fix 3** turn stamping choice: dropped
  `read_state_turn_id` (blocking `state.json` I/O per wake hit);
  `WakeDetected.turn_id` now stamps the last-known turn from
  PlayAck/StartCapture. Reducer contract intact (`domain.py` untouched).
- `c60ee59` **Fix 3** AnchorCleared choice: dead emissions on
  `CloseSession`/`RestartAudio` dropped (reducer `_abort` nulls the
  session first; tracking still clears producer-side). Fault-path
  emission retained and tested admittable through the reducer.
- `455862d` **Fix 3** wording: Smart Turn protocol-widening +
  reserved-not-registered (code, deployment doc); deployment title
  current.
- `a9f9000` **Fix 3** two-turn same-session anchor continuity test
  (audio counter 1 → reducer WINDOW_EXPIRED mint 2 → next enrol
  mints audio v2).

Suites after fixups: laptop **888 passed / 2 skipped** (baseline
875/2; +13 tests), Pi **890 passed** (baseline 877), mypy strict
clean (16 files), ruff clean. Bounded runs throughout (`perl alarm`
locally, `timeout` on the Pi, scratch checkout `~/tars-os-test`).

Deferred, explicitly not in this round: GateResult decoupling from
Whisper decode (CAM++ milestone; currently always past the 1200 ms
gate deadline, acceptable with UNKNOWN verdict) and live
human-voice wake verification (needs the owner at the robot;
orchestrator runs it).
