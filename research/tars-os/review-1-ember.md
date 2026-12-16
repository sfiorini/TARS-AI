# Review round 1 — Muse Ember findings (19) and dispositions

Reviewer: `pi/opencode-go/muse-ember-1.1-free` (xhigh), blind to Hydrogen. Target:
`TARS-OS/docs/plans/2026-12-13-tars-os-design.md`.

Disposition key: **ACCEPT** (fix now) · **ACCEPT-CUT** (remove from MVP) · **REJECT** (with reason) ·
**DEFER** (phase move / owner decision).

---

## P0 — blocking

### E1 [P0] MVP is not shippable by one person; the Rust audio process is the cut
**Mechanism:** six processes × two languages × hand-rolled cross-language IPC × four spikes ×
Studio v2 × skills/MCP sandbox × memory remote consolidation. Every cross-language edge doubles
debugging: no shared types, no codegen for the framed-JSON protocol, two toolchains on a Pi.
**Failure:** months spent making cpal/PipeWire and IPC merely connect; M2 (the owner's #1
complaint) slips behind plumbing; the old "unreproducible flakiness" reappears at the IPC boundary.
**Fix:** drop Rust `tars-audio` + the memfd PCM plane. Audio = one Python asyncio process over
sherpa-onnx/ORT native libs (the math is already C++; glue is 10–25 %, not the defect). Keep
process isolation. Keep Rust for `tars-servo` **only if** S2 proves a Python 50 Hz loop with
precomputed splines insufficient — the predecessor's jerk was its ±1-step algorithm, not Python.
Defer Studio v2 and the MCP/skills install flow to Phase 2.
**Confidence:** inferred
**Disposition: ACCEPT-CUT.**

### E2 [P0] `cpal` cannot open `echo_cancel_source`; PipeWire topology unspecified
**Mechanism:** `echo_cancel_source` is a PipeWire/PulseAudio node, not an ALSA card. cpal has no
PipeWire/PulseAudio backend — it enumerates ALSA only. PipeWire is a per-user session
(`/run/user/<uid>`); a system unit has no session, and the design never specifies `User=`,
`XDG_RUNTIME_DIR`, or a libpipewire/libpulse binding. The only cpal-compatible path (ALSA
`default` via pipewire-alsa) silently falls back to a raw `hw:` card — the predecessor's exact bypass.
**Failure:** `tars-audio` starts healthy, captures raw audio with no AEC, bleed returns inside a
"correct" architecture, no startup assert compares the opened device against `echo_cancel_source`.
**Fix:** specify the real binding before M2 — libpipewire/libpulse, or run as a user unit under the
PipeWire owner with explicit `XDG_RUNTIME_DIR`, open ALSA `default`, and **assert via `pw-dump`/
`pactl` that the resolved source is `echo_cancel_source`, refusing LISTENING otherwise.** Add to
`tars-doctor` and to S1's pass criteria.
**Confidence:** inferred
**Disposition: ACCEPT.** Verified against cpal's backend list; this is a real design error.

---

## P1 — rework or feature does not work as specified

### E3 [P1] MVP gates on presence signals the MVP cannot emit
**Mechanism:** D6 excludes vision, yet §4.2 (`FOLLOW_UP + VISION_UPDATE`), §4.3's best/group rows,
the §4.5 ≥2-faces test and M5's hardware exit all consume `person_count`/`owner_gazing_at_robot`.
In MVP `presence` is permanently UNKNOWN, so two tests and one transition are dead code; worse, a
zero-initialised `presence` would open the full window in exactly the owner's complaint scenario.
**Fix:** delete face rows from MVP policy, mark Phase-2-only. MVP rule stated once: follow-up only
inside the post-reply window **and** only for (a) anchored-speaker match or (b) an answer to a
pending question within 2.5 s, plus vocative rejection; outside the window, wake word or tap only.
State plainly that with no camera TARS cannot detect that the owner turned to a friend. Presence
MUST default to UNKNOWN when vision is absent. Remove the ≥2-faces test and the `VISION_UPDATE`
transition from MVP.
**Confidence:** verified
**Disposition: ACCEPT.**

### E4 [P1] "≤100 ms barge-in" is arithmetically incompatible with the 200 ms sustain
**Mechanism:** onset→silence cannot be <200 ms by construction, before 10–21 ms PipeWire blocks,
~32 ms VAD chunking, UDS→reducer latency, TTS kill, ring flush and downstream USB buffers.
The ≤100 ms figure can only measure trigger→ring-zero — not what the owner hears.
**Failure:** the bench "passes" while the owner still hears ~⅓ s of TARS over him.
**Fix:** restate onset→silence ≤400 ms (200 ms trigger + ≤200 ms abort); define the measurement
point (mic PCM onset → last non-zero sample at speaker); make that the M2 gate; delete the 100 ms
claim everywhere.
**Confidence:** verified
**Disposition: ACCEPT.**

### E5 [P1] AEC underspecified exactly where the predecessor's tuner found failure modes
**Mechanism:** (1) config omits `echo_suppression_level` and `delay_agnostic`, which the old
`aec.py` auto-tuner sweeps over 14 configs *because* separate USB mic/speaker clocks drift; graph
rate is detected at runtime, not hardcoded. (2) No adaptive-filter convergence gate → residual echo
in the first utterance after boot can sustain-trigger VAD → **TARS barge-ins on itself**. (3) "No
software gain" is stated but no hardware gain staging is specified; removing 13× digital gain stops
clipping but does not change the 1.38× amplitude (2.8 dB) SNR — which is never budgeted or targeted.
(4) S1 has no numeric gates at all.
**Fix:** adopt the tuner's parameter set (incl. `delay_agnostic`, suppression levels, runtime graph
rate); add an AEC-convergence/readiness signal to `AUDIO_READY` (no barge-in trigger until warm);
specify and persist hardware mic gain in WirePlumber/udev; give S1 numeric gates — post-AEC SNR,
KWS trigger/FA rate, double-talk WER in the actual room.
**Confidence:** verified
**Disposition: ACCEPT.**

### E6 [P1] Front-runner STT repeats the predecessor's Italian trap and breaks gesture sync
**Mechanism:** Moonshine has **no Italian in any version** and **no word timestamps** — the two
defects §1 criticises in the predecessor. §8.5/§9.2 need word-level timings. The Italian-capable
Parakeet-v3 needs 1.5–2.0 GB, invalidating §5.3's ~350 MB budget and colliding with the local LLM.
R3's measured chain (527–630 ms decode, ~1.44–1.55 s TTFA) contradicts §5.5.
**Fix:** decide language scope explicitly — either MVP is English-only (a D6-level constraint with
`languages={'en'}` enforced) or rebudget §5.3/S4 around Parakeet/whisper.cpp and drop the local LLM
from the concurrent set. Pick STT by measured EN+IT WER **and** timestamp availability. Delete
Moonshine as default if Italian or gesture sync is in scope.
**Confidence:** verified
**Disposition: ACCEPT** — owner decision required (language scope).

### E7 [P1] Reducer has no barge-in from THINKING, no wake from SPEAKING, and no GATING state
**Mechanism:** (1) `THINKING` lacks `USER_BARGE_IN` — interrupting during the 0.75–1.5 s thinking
gap is the most common real interruption; the event is dropped, then `TTS_FIRST_FRAME` speaks over
the user. Cross-process ordering makes barge-in-before-first-frame legitimate. (2) `SPEAKING` lacks
`WAKE_DETECTED`, so "Hey TARS" cannot interrupt TARS. (3) §4.3's gate is a multi-event async
sub-protocol (Smart Turn → CAM++ → semantic/vocative, each from a different process) with no
gate-pending state and no rule for a timer expiring mid-gate — the sub-state machine would be
invented inside the effect executor, exactly where the old races lived.
**Fix:** add `USER_BARGE_IN` to THINKING and `WAKE_DETECTED` to SPEAKING (as barge-in), with tests
for both orderings; add an explicit `GATING` sub-state (or gate fields + deadlines in `World`)
covering score arrival, timeout and window-expiry-during-gate; count it honestly in the line budget.
**Confidence:** verified
**Disposition: ACCEPT.**

### E8 [P1] CAM++ gate rejects exactly the short follow-ups M2 requires
**Mechanism:** CAM++ needs ≥1.2 s voiced; the follow-ups that make wake-once work are "yes",
"no", "and tomorrow?" — under 1.2 s → UNKNOWN → rejected. So M2's own exit criterion depends on
utterances the gate cannot verify. "Semantic continuation" has no specified implementer: cloud LLM
would leak household speech off-device (contradicting §4.3's own privacy rationale); local
Qwen3-0.6B has no accuracy evidence for a decision that defines the headline feature. The anchor is
captured from a 1.5 s pre-roll contaminated by KWS latency and other speakers; on turn 1 the gate
compares the speaker against an anchor from that same utterance.
**Fix:** specify implementer + deadline; MVP = local-only rules + CAM++ as **veto** (reject only on
confident mismatch), accept short in-window utterances when speaker-match **or** ≥2 tokens with no
other-person vocative; calibrate in S3 on the owner's clips; make M2's exit a measured follow-up
acceptance rate, not a scripted 10 turns.
**Confidence:** inferred
**Disposition: ACCEPT.**

### E9 [P1] Schema regresses R4's tested design; consistency unimplementable as written
**Mechanism (verified on SQLite):** (1) standalone `memory_fts`/`memory_vec` virtual tables with no
`memory_index`, triggers, `vec0.is_active` or `superseded_by` → deleting a fact orphans FTS and vec
rows (R4 Test 4 showed exactly this). (2) without `is_active`, k=1 ANN + JOIN post-filter can return
zero rows when the nearest vector is an invalidated fact (R4 Test 1). (3) `UNIQUE(entity_id, alias)`
still permits two entities sharing one alias (R4 Test 2). (4) `facts_live` works **only** if the code
UPDATEs `valid_to` **before** INSERTing — insert-then-update fails `UNIQUE constraint failed` inside
the transaction; the design never pins this order and §7.3 step 5 invites insert-first.
(5) `entity_id` nullable + SQLite treating NULLs as distinct → NULL-entity facts silently bypass the
single-live-fact invariant.
**Fix:** adopt R4 §6 schema verbatim (`memory_index` + triggers + `vec0(doc_id PK, is_active,
embedding … cosine)`), non-unique canonical names + disambiguator, per-alias uniqueness, pin
"UPDATE valid_to first, then INSERT, one transaction" as a tested invariant, `entity_id NOT NULL` for
single-valued predicates, add the FTS5-sanitisation step (raw utterances like `What's Alex's dog?`
crash unescaped MATCH).
**Confidence:** verified
**Disposition: ACCEPT.**

### E10 [P1] "<50 ms recall" contradicts R4's own embedding numbers
**Mechanism:** R4 measured bge-small INT8 at 25–45 ms (its pick was arctic-embed-xs at 15–30 ms);
the design's 10–15 ms appears nowhere. ANN budgeted 3–5 ms vs R4's 6–12 ms. Stacked honestly the
budget is consumed before contention. WAL readers are **not** blocked by a writer (verified), but
WAL admits one writer → long consolidation starves the "<5 ms" hot-path writes; and recall +
embedding + consolidation all run on the single `tars-core` event loop that also owns the reducer,
so a 40 ms embed stalls every subsystem.
**Fix:** use arctic-embed-xs (or publish a bge-small Pi 5 measurement); move embedding and
consolidation off the reducer loop (worker thread/process, bounded queue, cancellable batches,
transactions chunked ≤50 ms); restate as p99 under consolidation load with the WAL reader path
explicitly snapshot-based.
**Confidence:** inferred
**Disposition: ACCEPT.**

### E11 [P1] Smart Turn stacking breaks the ≤550 ms budget
**Mechanism:** 8 MB figure credible; arithmetic is not. R3 measures the VAD+Smart Turn *trigger* at
240 ms (not 30–80 ms of pure inference); + ASR finalisation 527–630 ms (Italian-capable) + CAM++ 50–100 ms
after EOT serialises to 700 ms–1 s. "Run on each candidate pause" during hesitant speech multiplies
inference with no throttle/cache/input cap ("<1800 ms cap" is ambiguous between audio window and
deadline); every forced commit cuts off a user whose pause is longer.
**Fix:** rebudget with measured costs; overlap CAM++ with the ASR tail instead of after EOT; throttle
Smart Turn to one inference per pause with a minimum re-trigger interval and a stated max audio
window; raise the end-of-transcript target to what the STT actually delivers; S3 gate = false-cut
rate on the owner's cadence.
**Confidence:** inferred
**Disposition: ACCEPT.**

### E12 [P1] 41-byte burst silently corrupts poses when MODE1 auto-increment has reset
**Mechanism:** byte math (1+40 + 0x06) and OCH=0 latching verify against the datasheet; raw
`I2C_RDWR` does sidestep the 32-byte SMBus cap. But multi-byte register advance requires
**MODE1 AI=0x20**, and the predecessor documents this chip's logic-reset defect ("MODE1 falls back to
0x01 while the device still ACKs"). Without AI, a 41-byte burst writes all 40 bytes into LED0_ON_L,
last byte wins, channels 1–9 freeze, **no I2C error**. §8.7's "verify MODE1=0x20" is an exact-value
test the predecessor deliberately avoids (it masks `& 0x20`, since ALLCALL/RESTART legitimately vary),
and repair is rate-limited → garbage poses for up to the repair interval while reporting healthy.
Also `pwm-pca9685` writes per-channel; the burst needs raw `i2cdev` code the design never scopes.
**Fix:** gate every burst on a fresh MODE1 read with `(mode1 & 0x20) != 0` and `mode2 == 0x04`; on
failure fall back to per-channel writes and re-init before resuming — never burst blind. S2 must
include reset injection (force MODE1=0x01 mid-run) and name the raw-i2c path.
**Confidence:** verified
**Disposition: ACCEPT.**

### E13 [P1] Licensing table contradicts itself; GPL / gray-area / NC derivatives ship in MVP
**Mechanism:** (1) "Piper code MIT" is wrong (GPL-3.0 via espeak-ng); a subprocess boundary is "a
judgement call, not a certainty" — if TTS is required to speak, D5's permissive-only rule is not met
in substance. (2) sherpa-onnx KWS listed as clean Apache-2.0 while R8 flags the GigaSpeech KWS
weights as "no explicit grant — gray area". (3) Studio v2 requires a Three.js GLB **converted from
CC-BY-NC STLs** — a vendored derivative, contradicting §16's own "referenced, not redistributed".
(4) `reachy-gestures` ONNX appears in no licence row. (5) §6 still lists SenseVoice despite its
restricted model licence. (6) D2 imports a persona card from a CC-BY-NC predecessor into a
supposedly commercial-open artefact.
**Fix:** correct the Piper/Kokoro row; make the owner choose (a) GPL-isolated TTS + amended D5,
(b) last-MIT Piper + non-espeak G2P, (c) permissive engine (Kitten TTS); verify sherpa KWS weight
terms; build the twin from original geometry, not converted NC STLs; add licence rows for
reachy-gestures and every bundled model before M2.
**Confidence:** verified
**Disposition: ACCEPT** — owner decision required (licence route).

### E14 [P1] Skills "sandbox" is an import allowlist, not a sandbox
**Mechanism:** `ast.parse` + import-name allowlists are bypassed by `__import__`, `getattr` chains,
`builtins`, and plain file I/O; §10.1 applies this to LLM- or zip-supplied scripts **and executes
them on the robot via a "dry-run" button**. bwrap is specified for MCP only, not skills. §14 puts
secrets in a root-owned 0600 file but never specifies per-unit `User=`; bwrap's read-only `/` still
exposes the secrets file unless masked (unstated); unprivileged bwrap needs user namespaces, often
restricted on Raspberry Pi OS, with no fallback.
**Failure:** a poisoned/hallucinated skill reads the API keys or the memory DB (face/speaker
embeddings, "never leave the device") during a casual "configure this".
**Fix:** run skill scripts under the same bwrap confinement as MCP (ro root, empty tmpfs home, no
secrets mount, seccomp if available); delete the allowlist-as-sandbox claim; per-unit `User=`;
secrets readable only by a broker that injects by fd/env into approved stdio children; namespace
availability check in `tars-doctor` with an explicit refuse-to-run path.
**Confidence:** inferred
**Disposition: ACCEPT.**

---

## P2 / P3

### E15 [P2] TTS abort path assumes a subprocess model the design contradicts
Persistent subprocess vs spawn-per-utterance is never reconciled; in-process ONNX `session.run()` is
unpreemptible (≈325 ms tail at Piper RTF 0.13, worse for Kokoro 0.51). **Fix:** one execution model
(persistent subprocess, consistent with GPL isolation), cap first clauses ~12 words, check a
cancel-generation counter before/after inference and drop stale chunks at the ring — never rely on
kill latency; measure in S4. **ACCEPT.**

### E16 [P2] §4.5 tests prove the reducer, not the system that reintroduced the bug class
Untested: effect-executor cancellation races; cross-process UDS event ordering; process death
mid-turn (only "audio device disappears" is covered); `turn_id` regeneration after `tars-core`
restart while `tars-audio` still delivers old-turn events. Replay overclaims determinism (replayed
effect durations differ from live). Continuous PCM recording ≈115 MB/hour on SD, retention
unspecified. **Fix:** executor-level tests with a scripted fake-effect harness in adversarial orders;
kill -9 each unit mid-turn; persist a boot epoch + monotonic turn counter; restate replay as
event-order not timing reproduction; specify capture retention. **ACCEPT.**

### E17 [P2] Servo OE fail-safe depends on line-release semantics and new wiring
A GPIO output latch **survives process death**, so the pin keeps OE enabled; the fail-safe only
works if the line is requested via libgpiod (released on exit) and an external pull-up is fitted and
wins gate leakage — neither specified. Also new wiring against frozen D1, not called out. Asymmetric
failure: OE disabled → legs drop torque → robot falls; OE stuck → frozen pose against stall.
**Fix:** specify libgpiod request + pull-up value + boot pin state; prove crash→OE-disabled with
kill -9 as an M4 exit item; acknowledge the wiring change vs D1; define INA260 thresholds per motion
class with legs-last torque shed (arms first). **ACCEPT** (with D1 flag).

### E18 [P2] No schema versioning; the 60 s rollback will loop on migrated data
R4's trigger-based schema makes evolution a data migration, not a code swap; rollback restores old
binaries against a new-schema DB → crash loop or silent inconsistency. "Health check" undefined to
functional depth. TOML vs SQLite settings precedence unstated (UI can edit a value boot never reads).
**Fix:** `PRAGMA user_version` migrations with tested up/down (or expand-only); define health
functionally (audio graph correct, KWS heartbeat, servo loop alive, reducer responsive); single
precedence rule with the UI showing the effective value. **ACCEPT.**

### E19 [P2] Local-LLM entry filler defeats the ≤350 ms wake→ack budget
KWS already costs 160–320 ms; Qwen3-0.6B filler adds ~450–600 ms → ack at ~600–900 ms, and the
command spoken right after the wake word arrives during `ATTENDING` before `LISTENING` — risking
clipped first syllables since the design never states ASR consumes the pre-roll.
**Fix:** ack = cached clip/chime only (≤80 ms, pre-opened stream); delete the local-LLM filler from
the wake path; specify that LISTENING's ASR is seeded with the pre-roll PCM. **ACCEPT.**

### E20 [P3] Audio-sample clock has no transport in the IPC design
Rings, memfd PCM and UDS JSON are defined, but nothing carries the sample counter from `tars-audio`
to `tars-servo`/`tars-display`. Rate (48 k graph vs 16 k ASR vs TTS native), PipeWire-quanta
reconciliation and counter-reset-on-restart are unspecified — the most timing-critical cross-process
signal, undesigned. **Fix:** one read-only shm atomic sample counter (or UDS clock messages at clip
start + rate) published by the audio process, with epoch/reset semantics; log
`(sample_counter, turn_id)` on every gesture trigger. **ACCEPT.**

---

## Verdict themes

1. **Scope is the top risk, not the technology.** Two P0s are both "this cannot be built by one
   person as specified". The cut is Rust-audio and the memfd plane.
2. **The design's weakest layer is the one it most confidently asserted:** the 100 ms barge-in
   number, the <50 ms recall, and the ≤550 ms transcript budget are all arithmetically wrong when
   stage costs are summed honestly.
3. **The predecessor's own fixes are being discarded.** Its AEC tuner knew about `delay_agnostic`
   and clock drift; its servo code knew MODE1 resets to 0x01. The rewrite must import those lessons,
   not just its lessons' conclusions.
4. **Licensing is not a footnote.** Under D5 the voice stack as specified cannot ship.
