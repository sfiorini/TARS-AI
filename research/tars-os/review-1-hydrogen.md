# Review round 1 — Hydrogen findings (17) and dispositions

Reviewer: `antigravity/gemini-4-hydrogen` (xhigh), blind to Ember. Target:
`TARS-OS/docs/plans/2026-12-13-tars-os-design.md`.

## P0

### H1 [P0] PCA9685 `OE`→GPIO + pull-up is electrically unsound and violates D1
**Mechanism:** board VCC is fed from Pi **5 V** (hardware.md), so `V_IH(min) = 0.7 × VDD = 3.50 V`.
A Pi 5 GPIO drives **3.3 V** → below `V_IH`, so OE cannot be pulled high reliably; pulling OE to
5 V exposes a non-5V-tolerant 3.3 V pin. No OE wire or pull-up exists in the frozen build.
**Failure:** must modify wiring/buy parts against D1; 5 V on the GPIO can damage the Pi; 3.3 V leaves
servos unable to disable on crash.
**Fix:** remove the mandatory OE rewire from MVP; on clean stop/fault use `MODE1` `SLEEP` bit +
`FULL_OFF` in software; defer OE fail-safe to the deferred-upgrades table, gated on proving
`VCC = 3.3 V` and a level-safe circuit. **verified · ACCEPT.**

### H2 [P0] Exact `MODE1 == 0x20` watchdog falsely fails a healthy chip and loops re-inits
**Mechanism:** MODE1 keeps `ALLCALL`(0x01) on reset and `RESTART`(0x80) in normal operation — observed
as `0xA1`/`0xA0` in `docs/servo-watchdog.md`. Exact equality fails every healthy tick → constant
re-init wipes PWM registers mid-move. Conversely testing only bit 0x20 misses `MODE1 = 0x30`
(SLEEP set, oscillator stopped).
**Fix:** check `(mode1 & 0x70) == 0x20` (AI=1, SLEEP=0, EXTCLK=0) **and** `mode2 == 0x04` exactly.
**verified · ACCEPT.** (Stricter and more correct than Ember's `& 0x20`.)

### H3 [P0] MVP addressee gate either hijacks human speech or breaks the 10-turn follow-up
**Mechanism:** (a) `anchor_embedding` is captured from the 1.5 s **pre-roll before** the wake word —
that window holds silence or a *previous* speaker; TAP has no speech at all; "Hey TARS" alone is
<1.2 s voiced, below CAM++'s minimum. (b) With `presence=UNKNOWN` and no published UNKNOWN row, the
gate either rejects short/topic-shifting follow-ups (breaking M2's own exit) or skips verification so
the owner's human-to-human speech still matches the anchor for 6.5–8 s. (c) `AddresseeGate` runs on
**all** LISTENING turns, not just `source=follow_up`, so "Hey TARS, tell Alex…" can be rejected; and
barge-in fires on *any* 200 ms post-AEC VAD regardless of speaker or room chatter.
**Fix:** capture/refresh the anchor from the **first LISTENING utterance** with ≥1.2 s voiced; skip the
gate entirely on `WAKE_DETECTED`/`TAP`; define an explicit MVP `UNKNOWN` policy; add a user-visible
**conversation-lock / group-mode toggle** setting `window = 0` without vision; require speaker or
wake confirmation for barge-in in group mode. **verified · ACCEPT.**

### H4 [P0] Schema breaks multi-valued facts, KNN filtering, and atomic index deletes
**Mechanism:** (1) `UNIQUE(entity_id, predicate) WHERE valid_to IS NULL` permits **one** `likes`,
**one** `allergy`, **one** `has_pet`, **one** job — multi-valued predicates throw `IntegrityError`.
(2) `vec0(embedding)` without inline `is_active` + `memory_index`: vec0 runs KNN *before* JOIN/WHERE,
so invalidated facts consume top-k and the join returns 0 rows. (3) Missing `trg_*` delete triggers,
`disambiguator`, `reminders.status`/`trigger_type`, `sync_outbox` (§7.2/§7.3 reference it), and
R4's `clock_synced()` guard for Pi 5 cold boots without an RTC battery.
**Failure:** second preference crashes; "where do I work?" returns nothing or a superseded job;
deleted memory stays searchable; un-synced boots misfire reminders.
**Fix:** replace §7.5 with R4's tested schema: non-unique `idx_facts_active` + app-level
single-valued-predicate invalidation, `memory_index` + FTS5/vec0 sync triggers, inline `is_active`,
`disambiguator`, `reminders.status`, `sync_outbox`, `clock_synced()`. **verified · ACCEPT.**

### H5 [P0] `tars-audio` mixes two incompatible AEC architectures and cannot see user PipeWire
**Mechanism:** (1) §3 sends PCM+AEC-ref over `memfd` (R8's *in-app* sonora design) while §5.1
delegates AEC to *PipeWire*, which owns its own reference — mutually exclusive. (2) cpal uses ALSA
unless built with the optional pipewire feature and **silently falls back** PipeWire→PulseAudio→ALSA;
PipeWire runs in a **user session** needing `XDG_RUNTIME_DIR` (predecessor had no user systemd
journal), while §14 specifies system units. (3) Flushing the 20 ms userspace ring does not drain
samples already inside `echo_cancel_sink`/USB ALSA ring. (4) `mlockall(MCL_FUTURE)` on the process
hosting ONNX models locks ~280 MB of dynamic arenas into RAM → MemoryMax/OOM.
**Failure:** boots deaf on raw ALSA (bleed returns); barge-in flushes the app ring while PipeWire
finishes playing buffered TTS; OOM under MCL_FUTURE.
**Fix:** one AEC owner (PipeWire), one binding that can actually address it, fail-closed startup
check with **no ALSA fallback**, drop the memfd AEC-ref, flush/pause the PipeWire playback stream
(not just the ring), and remove `MCL_FUTURE` from any process running ONNX. **verified · ACCEPT.**

## P1

### H6 [P1] FSM: unguarded timers, missing LISTENING exits, no cancel on THINKING timeout
**Mechanism:** (1) `THINKING + TURN_FAILED/TIMEOUT` neither bumps `turn_id` nor emits
`CancelLLM/CancelTools/CancelTTS` — a 16 s MCP tool then streams clause 1 to TTS while the FSM sits
in `IDLE`. (2) `max_turn` has no transition row; if Smart Turn says "incomplete" and the user stops
talking, `NO_SPEECH_TIMEOUT` cannot fire (speech occurred) and no `EOT_CAP_TIMEOUT` exists →
**permanent LISTENING deadlock on "Um…"**. (3) `SPEAKING→LISTENING` and `FOLLOW_UP→LISTENING` don't
restart the timers. (4) Only two events check `turn_id`; a timeout queued just before
`WAKE_DETECTED`/`SPEECH_START` kills the new turn. (5) `SPEAKING` lacks `TURN_FAILED`; group room
enters `FOLLOW_UP` with `window=0` instead of going straight to `IDLE` (queue race).
**Fix:** add `event.turn_id == current` to every timer; bump `turn_id` + emit all cancels on every
abort/timeout; add `ATTENDING` timeout, `MAX_TURN_TIMEOUT`, `EOT_CAP_TIMEOUT`,
`SPEAKING + TURN_FAILED`, and direct `SPEAKING→IDLE` when `window == 0`. **verified · ACCEPT.**

### H7 [P1] Hybrid split violates D4 (zero documented Python fallback) and forfeits R8's RAM win
**Mechanism:** D4 requires "a Python-only fallback documented for every Rust component" — the design
documents none. Both Rust candidates are unjustified: `tars-servo` runs at 50 Hz where R7 already
verified Python `smbus2.i2c_msg` + `SCHED_FIFO` removes frame skew (PWM edges are hardware-timed);
`tars-audio` delegates AEC to C++ PipeWire and ML to C++ ORT, and R8 marks Rust `sherpa-onnx` STT
parity **unverified** while Python parity **passed**. Meanwhile R8 justified Rust by moving
`tars-core`/`tars-display` to Rust to avoid 700+ MB multi-process Python RSS — the design keeps 3–4
Python processes, so it pays dual-toolchain cost with no RAM payoff.
**Fix:** two coherent options, pick one — (a) Python-only MVP processes, profile, port hot paths
later; (b) full R8 System-1-in-Rust + Rust core. Document the Python fallback per component either
way. **verified · ACCEPT** (recommend (a) for MVP).

### H8 [P1] D2/D5 violations written into the design: `module_ui_*` reuse, NC GLBs, KWS/Piper licences
**Mechanism:** (1) §12 says "reuses proven code paths from the fork's `module_ui_*`" — CC-BY-NC +
AtomikSpace dual licence, and a **direct D2 violation** (no module code copy-pasted). (2) §8.6
bundles "GLB from `3d Printer Files/`" — those CAD files are CC-BY-NC, contradicting §16's own
"referenced, not redistributed". (3) `sherpa-onnx` marked clean Apache-2.0 while GigaSpeech KWS
**weights have no explicit grant**. (4) Piper listed MIT; active `piper1-gpl` is GPL-3.0.
**Fix:** clean-room `tars-display`; permissive procedural Three.js geometry instead of converted
NC STLs; custom permissive KWS head before launch; correct the Piper row. **verified · ACCEPT.**

### H9 [P1] Co-speech gestures depend on an unbuilt "patched Piper" and violate causality
**Mechanism:** stock Piper VITS discards duration tensors; patching means re-exporting every voice
plus word→IPA alignment, and `Chunk.phoneme_spans[]` has no word strings to match `anchor_word`.
Kokoro and Fish provide no Piper phoneme durations. Causally: triggering at `word_start − 90 ms`
requires knowing `word_start` **before** that audio plays; with zero-delay chunk streaming it is
already in the past unless ≥90–250 ms of audio is pre-buffered (adding that straight to latency).
**Fix:** MVP gestures trigger on **clause onset + RMS energy envelope**; optional phoneme alignment
only when a whole clause is buffered; publish a shared atomic `sample_idx` clock. **verified · ACCEPT.**

### H10 [P1] Prefix-ordered NDJSON is unenforceable on cloud LLMs; LLM-supplied `epoch` is unsafe
**Mechanism:** GBNF enforces key order only in local llama.cpp; Claude/Gemini/OpenAI give no key-order
guarantee, so either TTS stalls until the object completes or escaped JSON leaks mid-token.
Interaction with native MCP `tool_use` is unspecified. An LLM-emitted `"epoch"` drops a reply on one
hallucinated integer. `reachy-gestures` classifies a **complete** sentence, so waiting for it delays
TTS start until after streaming should have begun.
**Fix:** remove `epoch` from LLM output (core tracks `turn_id` on transport); stream **plain text +
native tool calls** for cloud models; restrict prefix-ordered NDJSON to llama.cpp; use clause-onset
classifier/per cent prosody fallback. **verified · ACCEPT.**

### H11 [P1] Process topology omits four ML models; S4 measures the wrong load
**Mechanism:** `Smart Turn v3`, `CAM++`, the embedder, and `reachy-gestures` (~118 MB) appear in no
process row or budget table, so neither `tars-audio` nor `tars-core` owns them. `intra-op ≤ 3` across
3–4 ML processes = 9–12 workers on 4 cores. `tars-tts` as "subprocess per synth" cold-loads
60–350 MB per utterance. S4 gates only Qwen3-0.6B + Piper + KWS + VAD + AEC — omitting Moonshine,
Smart Turn, CAM++, display (10–30 % of a core), FastAPI, and 50 Hz I2C.
**Fix:** assign every model explicitly; warm persistent TTS worker; `intra-op = 1` per process; S4
runs the full set. **verified · ACCEPT.**

### H12 [P1] MCP sandbox violates D3 (`npx` needs Node) and is unrunnable as specified
**Mechanism:** allowlisting `npx` requires Node/npm on the Pi → **violates D3 "no Node at runtime"**.
`uvx`/`npx` need `PATH`, `HOME`, SSL certs, network and a writable cache; under `--clearenv
--unshare-net` with only `/var/lib/tars/mcp/<server>` writable they fail instantly. `--ro-bind / /`
lets any network-approved server read `/home`, SSH keys, and the memory DB.
**Fix:** drop `npx`; pre-resolve/install server envs into the server's own dir at approval time;
mount `/usr`, `/lib`, `/etc/ssl` minimally and hide `/home` + `/var/lib/tars`. **verified · ACCEPT.**

## P2

### H13 [P2] Spikes never test KWS/Moonshine against the real 1.38× SNR / 2482 Hz noise
S1 measures echo, S3 measures EOT — nobody measures Zipformer KWS false-reject/false-wake or
Moonshine WER on the robot's actual post-AEC noise. **Fix:** add both to S1/S3 with numeric gates.
**verified · ACCEPT.**

### H14 [P2] INA260 `<10.5 V` abort breaks AC/bench work; `vcgencmd` in a 50 Hz loop
INA260 is optional, sits on the 3S battery lead, while §7.3 expects AC+Wi-Fi operation — on AC or
unpopulated it reads ~0 V / I2C error and permanently soft-aborts all servos. Spawning `vcgencmd` at
50 Hz inside the `SCHED_FIFO` loop adds fork/exec RT jitter. **Fix:** gate the cutoff on
`battery_mode` **and** voltage >1.0 V; poll throttling at ~1 Hz off the RT thread. **verified · ACCEPT.**

### H15 [P2] Web UI is unauthenticated while it can approve RCE, upload skills, and drive servos
No bind-address restriction, no auth (the predecessor at least had session cookies), no CSRF/Origin
checks — while §10.3 allows network-capable servers on the same host. **Fix:** token/session auth +
strict Origin/CSRF on all mutating endpoints and WS actions; default bind `127.0.0.1` or LAN+auth.
**verified · ACCEPT.**

### H16 [P2] Milestone sequencing contradictions
M3 needs a "consolidation worker" while Phase 3 defers consolidation, and §7.3 defines consolidation
as a **remote** LLM call — no local consolidator is designed. M5 hides all of Skills, all of MCP,
display mode 1, and the 8-area UI, while M4 already needs Studio v2. M1 requires replay before the
producers of audio/motion exist. **Fix:** scope M1 replay to reducer JSONL (PCM in M2); scaffold the
web shell in M1/M2; decide the local-vs-remote consolidator explicitly; split M5 into M5 (tools/
skills/MCP) and M6 (display/soak). **verified · ACCEPT.**

### H17 [P2] v1→v2 converter has no ticks_per_deg; `tars-display` crash-loops headless
`config.ini` stores raw 0–600 pulse ticks with no degrees-per-µs scaling, and v1 steps lack masks or
`requires` clearance tags, so mechanical conversion mis-scales or drops collision guards. The display
is optional in D1 yet scheduled unconditionally, so a headless Pi crash-loops pygame.
**Fix:** parameterize v2 in normalized calibrated travel `[-1,1]` or require per-joint `ticks_per_deg`,
review converted clearance by hand, and gate `tars-display` on `display.enabled`/detected DRM with a
clean exit 0. **verified · ACCEPT.**

### H18 [P2] §4.5 omits stale-timer arrival, SPEAKING failure, and process-level cancel proof
Missing: stale timer queued as a new turn starts; stale `TTS_FIRST_FRAME`/`TTS_DONE` after a THINKING
timeout (passes silently today); `TURN_FAILED` during SPEAKING; fake-TTS integration proving
`CancelTTS` stops frames within the abort budget. **verified · ACCEPT.**

---

## Convergence with Ember (independent agreement — highest confidence)

| Issue | Ember | Hydrogen |
|---|---|---|
| cpal cannot address PipeWire / silent ALSA fallback | E2 P0 | H5 P0 |
| MVP not buildable by one person; Rust audio is the cut | E1 P0 | H7 P1 |
| Presence-gated policy references Phase-2 signals | E3 P1 | H3 P0 |
| ≤100 ms barge-in impossible with a 200 ms trigger | E4 P1 | H5/H6 |
| Schema regressions vs R4's tested design | E9 P1 | H4 P0 |
| Piper GPL-3.0 mislabelled MIT | E13 P1 | H8 P1 |
| CC-BY-NC STLs vendored as GLB | E13 P1 | H8 P1 |
| MODE1 watchdog test wrong | E12 P1 (`& 0x20`) | H2 P0 (`& 0x70`) |
| Servo OE fail-safe unsound w.r.t. D1 | E17 P2 | H1 P0 (electrical proof) |
| Smart Turn / latency budget arithmetic | E11 P1 | H11 P1 |
| Local-LLM filler defeats the ack budget | E19 P2 | H9/H11 |
| Audio-sample clock has no transport | E20 P3 | H9 P1 |

**Disagreements to adjudicate**
- **Rust scope:** Ember says cut Rust audio only; Hydrogen says the hybrid is incoherent and forces a
  choice between Python-only and full Rust. *Adjudication: Hydrogen is right on D4 compliance and on
  the missing RAM payoff. Take Python-only for MVP with a documented profiling gate before any port.*
- **MODE1 mask:** Ember `& 0x20`, Hydrogen `& 0x70`. *Adjudication: Hydrogen — it also catches SLEEP.*
- **Schema fix depth:** Ember says adopt R4 verbatim; Hydrogen additionally caught that
  `UNIQUE(entity_id, predicate)` forbids multi-valued facts at all. *Adjudication: both accepted;
  Hydrogen's multi-valued finding is the more fundamental defect.*
