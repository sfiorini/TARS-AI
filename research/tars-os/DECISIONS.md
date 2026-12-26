# TARS-OS — owner decisions (authoritative, 2026 run)

These override any research recommendation that conflicts with them. The design doc and
the phased plan MUST comply; where research recommends otherwise, record it as a
"deferred upgrade" rather than a plan item.

## D1 — Hardware is frozen as-is. No purchases.
Current, and only, hardware:
- Raspberry Pi 5 (8 GB), official PSU, SD card
- PCA9685 16-channel PWM servo driver @ I2C 0x40, 50 Hz (MODE2 must be forced to 0x04;
  known batch defect: green V+ terminal may be internally disconnected)
- INA260 current/voltage sensor @ I2C 0x41
- Buck converter on the servo rail, 1000 uF cap across V+/GND
- 10 hobby servos (0-3 legs, 4-9 arms)
- USB microphone + speaker (plain; NO hardware-AEC mic array)
- Optional 3.5" / 5" display; Pi CSI camera
- NO Hailo AI HAT+, NO ReSpeaker/XMOS array, NO RP2040/Servo2040 co-processor,
  NO serial-bus servos, NO external NPU box

### Consequences that must be designed around, not wished away
- **Echo cancellation must be software.** No hardware AEC exists, and the predecessor's
  speaker bleed measured 0.65-0.80 of full scale. AEC3 (or PipeWire echo-cancel with a
  properly wired reference/loopback) is mandatory for barge-in. This is now the single
  highest-risk item in the MVP and needs an early spike.
- **Servo smoothness must be solved in software on the PCA9685.** Jitter cannot be
  offloaded to a real-time co-processor. Mitigations available: write-only-on-change,
  eased target interpolation computed on the Pi, batched/blended I2C writes, avoiding
  per-frame Python overhead, and deduplicating PWM register writes.
- **Vision (Phase 2+) is CPU-only.** Presence/gaze at low frame rate, face recognition
  at ~2 fps, image description via the cloud LLM's vision API. No local VLM.
- **The servo rail and the Pi share a 5 V budget.** Power sequencing and per-joint
  acceleration limits are safety-critical, not polish.

## D2 — Greenfield repository.
New repo `TARS-OS`. Clean-room code. Import ONLY validated assets: servo calibration
values, movement JSON data, persona/character card, 3D print files, docs of record.
No module code is copy-pasted from the fork.

## D3 — Flask is dropped.
FastAPI + WebSocket event bus + lightweight SPA (Svelte), served statically. No Node
runtime on the robot.

## D4 — Hybrid language architecture.
Rust for the real-time core (audio I/O + AEC + servo/PWM loop + device bus), Python for
skills, vision glue, memory and the web API. A Python-only fallback path must be
documented for every Rust component, so the project stays maintainable by one person.

## D5 — Commercial door stays open.
Permissive licenses only. FORBIDDEN: InsightFace model weights (non-commercial),
Coqui XTTS (CPML), TEN framework (license restricts end-user-device deployment),
any CC-BY-NC component code. The fork's CC-BY-NC contributions and 3D files must not be
vendored into TARS-OS.

## D6 — MVP scope (revised by owner).
MVP MUST INCLUDE:
1. Fluid, wake-word-light conversation (the #1 complaint)
2. **Memory** — local-first, human-like, with the provider/remote tier optional
3. Expressive motion with emotion layering
4. Display mode 1 (dialog + voice wave)
5. New web UI (config, skills/MCP management, movement authoring)

MVP EXCLUDES: vision (camera/face/object recognition, security mode), display mode 2
(eye-following face), skill/MCP marketplace polish, local VLM.

## Open question deferred to the R8 verdict
Whether the Rust core is adopted immediately (recommended default: yes, limited to the
audio + servo hot paths) or after a Python-only MVP proves the architecture. Decided when
the design is presented, using R8's evidence.

## D7 — TTS licence route (owner decision, recorded)
Route **(a)**: **Piper (`piper1-gpl`, GPL-3.0) runs as a separate, replaceable process**
(`tars-tts`). The Python core stays Apache-2.0. GPL obligations attach to that binary only and
are documented in `THIRD-PARTY.md`.
Rationale accepted by the owner: every credible local neural TTS reaches `espeak-ng` (GPL-3.0)
for phonemisation, so "permissive only" and "an acceptable local voice" are in genuine conflict.
Piper wins on CPU (RTF 0.12-0.14), size (~60 MB/voice) and coverage (English + Italian).
Consequence: the project may NOT be described as "permissive only". It is
"Apache-2.0 core + one documented GPL-3.0 component behind a process boundary".
Routes (b) English-only non-espeak and (c) cloud-only remain available and require only a
`TtsProvider` swap.

## D8 — Language scope (owner asked what Parakeet is; default stands)
**MVP is English-only**, `languages={'en'}` enforced at config load.
- Default STT: `sherpa-onnx` streaming Zipformer int8 (~200 MB, streams, emits tokens+timestamps).
- Italian moves to Phase 2 via **`parakeet-tdt-0.6b-v3`** (25 European languages incl. Italian,
  FLEURS-IT 3.00% WER, CC-BY-4.0 weights, ~639 MB on disk, ~0.21 RTF on Pi 5 class hardware,
  batch-not-streaming) at **1.5-2.0 GB RAM**, which displaces the local Qwen3-0.6B router.
- Reversible at zero structural cost: STT sits behind `SttProvider` with a declared `languages`
  set, so this is a plugin swap plus a RAM re-budget, not a redesign.
- FORBIDDEN as Italian defaults (verified no Italian support): SenseVoice, Moonshine (all
  versions), Paraformer, Parakeet-v2, Distil-Whisper, MeloTTS.

## D9 — Spike review protocol (owner instruction)
When **all** spikes (S1–S5) are complete, they are reviewed by **Astra (`codex/gpt-6.3-astra`, xhigh)**
using the same drill applied to the design document:

- **Round 1 — full, cold.** Astra receives the spike reports and evidence, not the design's
  conclusions. Findings must be structured `{severity P0–P3, section, issue, failure_scenario,
  suggested_fix, confidence: verified|inferred}`. No praise, no restating.
- **Rounds 2..N — delta only, and ONLY the fixes.** The reviewer examines the specific findings from
  the previous round and the code that changed. Everything already signed off is out of scope and must
  not be re-raised. The *single* exception is a **genuinely new defect introduced by the fix** — new
  code that creates a new failure mode (e.g. round 7's `AudioStall` turn-id guard, which did not exist
  before the M1 fix and silently discarded the only audio-recovery path). A finding that merely restates
  an earlier concern, widens an already-accepted trade-off, or asks for polish is **out of scope** and
  is recorded as deferred rather than blocking.
- **Pre-existing delta rules:** Astra receives the previous round's findings with a per-finding
  disposition (FIXED / REJECTED+reason / DEFERRED) plus the change manifest, and is forbidden from
  re-reviewing unchanged material or re-raising REJECTED findings without refuting the stated reason.
  New findings are limited to: a fix that is defective, a fix that contradicts something else, or a
  stated gate that is not actually testable.
- **Astra must specifically check that each numeric gate was measured, not asserted**, that
  measurement conditions are stated (device volume, mic, room, sample rate, AEC in path), and that any
  claim of "measured" is supported by a reproducible script or command in the evidence file.
- Convergence: stop when a round produces no new P0/P1. Where Astra and the design disagree, record a
  CONTENTIOUS entry rather than silently picking one.
- Astra was rate-limited earlier in this session ("try again at 6:25 PM"); re-check availability before
  dispatching. Muse Ember (`pi/opencode-go/muse-ember-1.1-free`) is the standing second reviewer.

## D10 — Review with Astra BEFORE expensive steps (owner instruction)
No spike proceeds to an expensive/irreversible step (training runs, long downloads, multi-hour
compute, hardware motion) until **Astra (`codex/gpt-6.3-astra`)** has reviewed the plan for that step.
Purpose, in the owner's words: "we do not want to go through dead ends infinitely".

This is a pre-flight gate, distinct from D9 (the post-spike review). The brief must state what has
already been measured, what was already tried and failed, the exact next plan, and ask specifically
what to test cheaply before committing compute. Two dead ends in S5 (evaluation harness; then
"detects phrase, rejects nothing") are the reason this rule exists.

## D11 — Standing model assignments (owner instruction)
**Final review is ALWAYS Astra:**
- `codex` / **`gpt-6.3-astra`** (`reasoningEffort: xhigh`) — the only reviewer whose sign-off counts.

**Implementation work is done by one of:**
- `antigravity` / **`gemini-4-hydrogen`** (`thought_level: xhigh`), or
- `pi` / **`opencode-go/muse-ember-1.1-free`** (`thinking: xhigh`).

**Fallback order (owner instruction):** if Ember fails — provider 5xx, exhausted balance, rate limit,
or a dead run — **switch to Antigravity Hydrogen** rather than retrying the failing upstream. Do not
stall the work waiting on a provider. A failed run that wrote nothing is simply re-dispatched; a failed
run that left uncommitted work gets a checkpoint commit first, because a commit is the only thing a
provider outage cannot take away.

The orchestrator does not implement features itself; it writes plans, applies small corrections,
and adjudicates. Every implementation work package must be reviewed by Astra before it is considered
done, using the D9 drill (round 1 full and cold, then delta rounds restricted to verifying the previous
round's findings and defects introduced by the fixes).

Rationale, measured over this session: four of five spikes needed correction because the author of a
measurement graded their own work. Separating implementer from reviewer is what caught the AEC default
that silently reverted, the "0.000 Piper score" artefact, the contaminated "silence" recording, the
"nothing can move" false claim, and the whisper-vs-gate-deadline bug.

## D12 — Repository and push policy (owner instruction)
- Development happens in a **new dedicated repo, local first**: `/Users/stefano/Projects/TARS-OS`,
  `git init`'d, **no remote configured** until the owner says to push.
- The predecessor repo `TARS-AI` is the research and evidence archive only. No TARS-OS code lives there,
  and no TARS-AI module code is copied into it (D2).
- Push happens once M1 has passed an Astra review. Target: **`sfiorini/TARS-OS`**, created **private**
  initially — D5 keeps the commercial door open and the repo documents a GPL-3.0 TTS component, so a
  public history is a deliberate later decision, not a default.
- Evidence and reviews stay in `TARS-AI/research/tars-os/` (they reference the predecessor's code and
  measurements) and are not pushed into the product repo.

## D13 — Reviewer substitution when Astra's quota is exhausted (owner instruction)
Astra (`codex/gpt-6.3-astra`) has a **5-hour allotment**. When it is exhausted:

- **Substitute reviewer:** `pi` / **`opencode-go/glm-5.4`** with `thinking: max`.
- Use it for **both** review modes: round-1 full/cold reviews, and the delta rounds that verify only the
  previous round's findings plus defects those fixes introduced (D9 drill unchanged).
- Do not stall the work waiting for a reset, and do not silently downgrade the review scope — the
  substitute runs the same brief, the same finding format, and the same explicit sign-off line.

**Safeguard on the reviewer of record.** Any package the substitute approves is marked
`APPROVED (GLM-5.4, pending Astra confirmation)`. When Astra's quota resets, those packages get a
Astra **delta** pass — the substitute's findings, the dispositions, and the code diff — not a full
re-review. A substitute approval is therefore a green light to proceed, not a permanent sign-off.
Conversely, a substitute **rejection** is treated exactly like an Astra rejection: it blocks.

Rationale: five rounds of the same brief have shown that the value comes from an adversarial reader who
is not the author, not from any specific model. But changing the reviewer of record mid-project is worth
recording and worth re-confirming once, or a defect that a particular model happens to share would
travel unreviewed.

## D12 amendment — remote is live (private)
`sfiorini/TARS-OS` now exists on GitHub as a **private** repository and `main` is pushed and tracking.

- Remote URL is **HTTPS**, not SSH: the loaded SSH key is not authorised for this account
  (`git@github.com: Permission denied (publickey)`), so `gh auth setup-git` supplies credentials instead.
- Repository is private **until the MVP is stable**, per the owner's instruction; making it public is a
  later, deliberate decision (D5 keeps the commercial door open and the repo documents a GPL-3.0 TTS
  component).
- Push cadence: after each approved package, not per commit. The review loop stays the gate on `main`;
  the remote is a mirror of reviewed work, never a substitute for review.

## D14 — Crew switch (owner instruction, 2026-12-14): Astra paused, two free reviewers

- **Implementation and/or review:** keep `antigravity` / **`gemini-4-hydrogen`** (`thought_level: xhigh`)
  — owner reports being "good on credits".
- **Astra (`codex/gpt-6.3-astra`) is paused.** Its quota is the scarce resource; reviews move to **two
  free-tier models** the owner will pick from the tested list below.
- **Review rules unchanged** from D9/D11: round 1 full and cold; **round 2 onwards re-reviews the fixes
  only** (plus defects the fixes introduced). Two reviewers run blind to each other; I merge and log
  CONTENTIOUS items.
- **Independence:** reviewers should differ from the implementer of the package under review.

### Free models, all smoke-tested (one-token reply, no tools) — all 10 WORK

| # | Provider | Model id | Result |
|---|---|---|---|
| 1 | opencode | `opencode/deepseek-v4.1-flash-free` | ✅ TARS-OK-1 |
| 2 | opencode | `opencode/flint-v1.1-free` | ✅ TARS-OK-2 |
| 3 | opencode | `opencode/hy4-flash-free` | ✅ TARS-OK-3 |
| 4 | opencode | `opencode/iceman-free` | ✅ TARS-OK-4 |
| 5 | opencode | `opencode/mimo-v2.6-flash-free` | ✅ TARS-OK-5 |
| 6 | opencode | `opencode/muse-ember-1.1-free` | ✅ TARS-OK-6 |
| 7 | opencode | `opencode/subq-savant-1.4-free` | ✅ TARS-OK-7 |
| 8 | pi | `opencode-go/iceman-contributor-free` | ✅ TARS-OK-8 |
| 9 | pi | `opencode-go/muse-ember-1.1-free` | ✅ TARS-OK-9 |
| 10 | pi | `opencode-go/subq-savant-1.4-free` | ✅ TARS-OK-10 |

Thinking-effort options vary per model (e.g. `muse-ember-1.1-free`: minimal…max; `flint`/`iceman`: no
thinking option; `hy4-flash-free`: t3:default/none/high; `deepseek-v4.1-flash-free`, `subq-savant-1.4-free`:
low/high/max). The owner will nominate which two become reviewers.


### D14 final crew (owner instruction, 2026-12-14)
- **Implementer:** `pi` / **`opencode-go/muse-ember-1.1-free`** (`thinking: xhigh`) — kept.
- **Reviewers (parallel, blind to each other):**
  - `antigravity` / **`gemini-4-hydrogen`** (`thought_level: xhigh`)
  - `opencode` / **`opencode/deepseek-v4.1-flash-free`** (thinking: high)
- **Reviewer fallbacks if either fails** (rate limit, 5xx, outage):
  - `pi` / **`opencode-go/subq-savant-1.4-free`**, `thinking: max`
  - and/or `opencode` / **`opencode/hy4-flash-free`**, thinking `high`
- **Rules unchanged:** round 1 full and cold; round 2+ **fixes only** (plus defects the fixes introduce);
  reviewers blind to each other; I merge and keep a CONTENTIOUS log for anything they disagree on.
- **Astra remains paused** (D14 above) — its quota is not spent while these are available.

## D15 — `pw-record` is the shipped capture mechanism (M2 P1, 2026-12-14)

Design §5.1 named PortAudio/`sounddevice` on `pipewire-pulse` with a PyGObject+libpipewire
fallback. Measured on the Pi: system PortAudio exposes only the raw ALSA hw device — no pulse
hostapi (`device="pulse"` and `"echo_cancel_source"` both fail), and hw fallback is forbidden.
**`pw-record --target echo_cancel_source` is the shipped capture path** (child process, explicit
named node, link-asserted); the sounddevice backend stays fail-closed for images with a pulse
hostapi (`TARS_AUDIO_BACKEND` selects). Accepted costs: no SCHED_FIFO 75 on the PCM thread,
100 ms pipe chunking. Both reviewers accepted the deviation conditional on recording it here.

## D16 — TTS voice = the owner's `TARS.onnx` (owner instruction, 2026-12-14)

The owner confirms `TARS.onnx` (the custom Piper voice from the old fork, 77,063,376 bytes,
22.05 kHz, `espeak` phonemes, 8 speakers, dataset `TARS_TrainingData`) is **his own asset**.
It is the **default and shipping TTS voice** for TARS-OS; `en_US-joe-medium` (CC0) is dropped
as the default.

- SHA-256 `954528ea187933ab9008f47b31cbf871e6708a8f01a1205f62a504bafd4f9fc4` (robot copies
  `~/TARS-AI/src/character/TARS/voice/TARS.onnx` and `~/voice-backups/TARS.onnx.orig` are
  byte-identical); config `TARS.onnx.json` SHA-256
  `7fe4a9edd3b913a44dee3419382d209c6bc16cd522ccd4af24fe953976928167`.
- Weight file NOT committed to git; env-configurable voice dir + sha256 verification on load
  (same pattern as the STT model / D15). `THIRD-PARTY.md` records it as **owner-supplied,
  provenance confirmed by the owner** (the old fork's ATTRIBUTION.md documents no dataset
  licence; on our side the owner's confirmation is the licence statement).
- The versioned `tars_dsp.toml` §6.2 chain still applies on top of the voice.

### D16 addendum — voice storage (owner, 2026-12-14)
- **Piper voices ARE stored in the project** (committed in the TARS-OS repo alongside the DSP
  manifest): `TARS.onnx` + `TARS.onnx.json` go in `models/` and ship with the repo, sha256-checked
  on load. (The STT whisper model stays out of git — only the Piper voice is committed.)
- **Fish Audio** cloud voice = a TARS voice from the Fish gallery selected by **reference id** in
  config — a drop-in, **never stored** in the project. Each voice provider is a drop-in swap.

### D16 addendum 2 — voice options and the future selector (owner, 2026-12-14)
- **`TARS.onnx` is default.** `en_US-joe-medium` (CC0) is **kept as a secondary / backup /
  fallback voice**, selectable by config (named voices registry, e.g. `tars` (default) and
  `joe`), each with its own sha256 manifest.
- Fallback is **explicit, not silent**: if the selected primary voice is missing/corrupt the
  process logs an error and uses the configured fallback voice (or refuses if none is
  configured) — never a silent swap.
- **Deferred UI feature (later milestone):** a voice selector in the web UI that lists available
  Piper voices, lets the owner **upload a new Piper voice** (`.onnx` + `.onnx.json`, drop-in) and
  **select the active one**. Same drop-in model for cloud voices (reference id).

## D17 — LLM brain = OmniRoute (`auto-fast-free`), provisional key (owner, 2026-12-15)

- The turn engine's LLM goes through **OmniRoute** on the LAN: `http://192.168.254.24:20128/v1`
  (the robot reaches it; verified 2026-12-15: `auto-fast-free` → gemini-3.5-flash-lite, TTFT
  **753 ms**; `auto-smart-free` → 2.0 s; the existing TARS key is scoped to `cxa/gpt-6-luna`,
  `deepseek-4.1-flash`, `hy4-flash`).
- **Default model: `auto-fast-free`** (owner decision). Configurable: base_url, model, protocol
  (OpenAI-compatible chat/completions **or** Anthropic messages — OmniRoute speaks both), and key,
  so the upstream provider is swappable without code changes.
- Key: **the working LibreChat bridge key is used provisionally** (in `/etc/tars/secrets.toml`,
  0600, never in the repo) until a dedicated TARS-OS OmniRoute key exists; swap = config only.
- OmniRoute is internal-network only for now; the owner may expose it publicly later — no code
  change needed (base_url is config).

### D17 addendum — base URL (owner, 2026-12-15)
- **`TARS_LLM_BASE_URL = https://omniroute.fiorinis.com/v1`** (public HTTPS endpoint), not the LAN IP.
  Verified from the robot: `GET /v1/models` 200 (0.33 s), `auto-fast-free` chat 200 (0.66 s, "OK").
  The LAN address `http://192.168.254.24:20128/v1` also works if the public route is ever down.

### D14 addendum — reviewer 2 provider change (observed 2026-12-15)
- `opencode/deepseek-v4.1-flash-free` (opencode provider) stalled twice on long review tasks
  (P4.5 R2: 1 item in 3.5 h; P5b R1: idle 4h18m) and `opencode/hy4-flash-free` stalled identically
  (P5b R1 fallback: 1 item in 3h44m). All three were cancelled; the pi/opencode-go path
  (`opencode-go/subq-savant-1.4-free`, thinking max) completed reviews promptly and did
  independent worktree-revert verification.
- **Standing reviewer 2 = `pi/opencode-go/subq-savant-1.4-free` (thinking max)** alongside Hydrogen.
  deepseek-free / hy4-flash stay available for short checks only; do not assign long review
  payloads to `opencode/*-free` without time-boxing.

### D14 addendum — additional fallback reviewer (owner, 2026-12-15)
- If both active reviewers (Hydrogen + subq-savant) are unavailable or stalled, the owner has
  authorised **`codex` / `gpt-6-luna`** (provider `codex`, reasoningEffort per codex options) as a
  further fallback reviewer. Same protocol: round 1 full/cold, round 2+ fixes only.

## D18 — Entry points: always-on wake + tap, both configurable, never both off (owner, 2026-12-15)

- **Always-on wake word is a shipped feature** (owner overrides the design §5.4 MVP deferral of
  always-on; the touch/3 s armed window was a retreat based on evidence, now an explicit choice).
  **Phrase stays "Hey TARS"** (owner-enrolled spotter). Detection stays local on the Pi.
- **Tap (touch-to-talk) stays as a feature too.**
- **Both are switchable on/off by configuration** (`TARS_WAKE_ALWAYS_ON`, `TARS_TAP_ENABLED`,
  default **on**), and **they may never both be disabled** — config load refuses both-off, and a
  runtime toggle refuses it too (fail closed, explicit error).
- Runtime toggling through the authenticated web API (token + Origin), with the web shell able to
  trigger a **tap** (`POST /api/tap`) and read/set the two entry flags.
- Consequence accepted: with always-on on, anyone saying the wake phrase starts a turn (wake
  bypasses the addressee gate). Design's always-on evidence gates (≥100 owner attempts/condition,
  100–200 natural confusers, ≈30 h negatives) are to be measured and reported rather than assumed;
  the detector is level-sensitive (normal voice hits, clipping misses).

## D19 — Milestone renumbering: residuals promoted to M4/M5/M6 (owner, 2026-12-16)

- The residual debts from M2/M3 are promoted to their own milestones **ahead of Motion**, under the
  same drill (plan → packages → two blind reviewers → 2/2 before deploy → evidence archived):
  - **M4 Residual hygiene** (`docs/plans/2026-12-16-m4-residual-hygiene.md`) — cheap, no owner
    present: consolidation scheduler re-gate + `reminders_truncated` boundary; Pi memory-stack
    RSS vs `MemoryMax=1G` + API latency + freed-rowid deferral record; reboot with a pending reminder.
  - **M5 Owner-present evidence gates** (`docs/plans/2026-12-16-m5-owner-evidence-gates.md`) —
    harness scripts → dry-run → supervised session + passive soak: D18 always-on gates (≥100
    attempts/condition, confusers, ≈30 h negatives), voice memory/reminder demo, second-speaker
    calibration, real-pipe >10 s verdict embed, S4 continuous-synthesis thermal rerun → threshold
    decisions. Owner-present steps are never launched in the same turn as their explanation.
  - **M6 Accepted-limitations record & guards** (`docs/plans/2026-12-16-m6-accepted-limitations.md`) —
    `docs/limitations.md` register (evidence, decision, revisit trigger per accepted MVP limitation)
    + guard tests + closure evidence.
- **Renumbered:** Motion → **M7**; Skills → **M8**; MCP → **M9**; Display & soak → **M10**; then
  Phase 2 (Perception) and Phase 3 (Presence & depth). Design §17/§11/§18 and STATE updated.

## D20 — Final milestone before Phase 2: comprehensive documentation + GitHub Pages user guide site (owner, 2026-12-16)

- Add **M11 Documentation & user guide site** as the **last milestone before Phase 2** (after M10
  Display & soak): full comprehensive documentation **in the repo** (`docs/`, authoritative source)
  plus a comprehensive **user guide site on GitHub Pages**, mirroring the owner's pi-stef setup
  (`github.com/sfiorini/pi-stef` + `https://sfiorini.github.io/pi-stef/`): VitePress under
  `docs-site/`, GitHub Actions Pages workflow (`docs.yml`: pnpm build → configure-pages →
  upload-pages-artifact → deploy-pages), home hero/features, nav/sidebar, local search, edit links,
  README fronting the site. Site renders the same `docs/` content (no duplicated drifting copies);
  Node is docs-build/CI only, never a runtime dependency (D3).
- Plan: `docs/plans/2026-12-16-m11-docs-site.md` (P1 repo docs content, P2 consistency audit + README,
  P3 VitePress site + Pages workflow, P4 publish + live verify, P5 closure/evidence).
- **Open owner decision (not assumed):** `sfiorini/TARS-OS` is private (D12) and GitHub Pages on a
  private repo depends on the account plan — choose (a) make repo public (check D16 `TARS.onnx`
  owner asset and other committed assets are OK to publish), (b) a separate public docs repo hosting
  the site, or (c) plan-capable private-repo Pages. Nothing is published until the owner decides;
  also choose VitePress (default, matches pi-stef) vs MkDocs Material if zero-Node is preferred.
- Roadmap now: M4 residual hygiene → M5 owner evidence gates → M6 accepted-limitations record &
  guards → M7 Motion → M8 Skills → M9 MCP → M10 Display & soak → **M11 docs + user guide site** →
  Phase 2 → Phase 3.

## M4 P2 decision record — freed-rowid aliasing stays deferred (2026-12-16)

- `memory_index.id` is `INTEGER PRIMARY KEY` without AUTOINCREMENT; `memory_vec` carries `doc_id` +
  `is_active` without provenance. A freed rowid reused by a new active `memory_index` row during a
  `sqlite-vec`-less interval can alias a stale vec row (SQLite reuses an INTEGER PRIMARY KEY only on
  max-rowid deletion or 64-bit wraparound).
- **Decision: no schema change in M4; stay deferred.** Implemented mitigations (precise):
  recall over-fetch (`over_fetch=3`, `k_inner = over_fetch * top_k`) absorbs orphan/inactive KNN
  slots but does not catch an already-aliased active row; `store_embedding(expected_text=...)` plus
  the fresh `is_active` read close the async-worker reuse window; reconcile-on-open purges un-reused
  orphans when vec loads.
- **Revisit trigger:** a concrete wrong recall hit reproduced locally → schema v2 candidate
  (AUTOINCREMENT or provenance column). Evidence: `docs/plans/2026-12-16-m4-residual-hygiene.md` P2,
  `research/tars-os/M4-evidence.md` P2c, `docs/STATE.md` §7.

## D21 — M11 decisions: repo public, project licence MIT, MkDocs Material (Node-free) (owner, 2026-12-16)

- **`sfiorini/TARS-OS` becomes public** (amends D12's "private"; flip happens at M11 P4 after a
  pre-publish audit for secrets/private content). **Project licence: MIT** — `LICENSE` added at repo
  root, `pyproject.toml` licence MIT (was Apache-2.0), `THIRD-PARTY.md` updated. Owner-provided
  committed assets (`models/voices/tars/TARS.onnx(.json)`, `models/wake-tars.npz`) are the owner's own
  and distributed under the same MIT terms; third-party components keep their own licences (piper
  GPL-3.0 isolated in `tars-tts`, etc.). D5 stays "permissive core, GPL TTS isolated".
- **Site generator: MkDocs Material (Python, Node-free)** — replaces the earlier VitePress sketch
  (pi-stef's Node/VitePress pattern is the look reference only: hero + feature cards, nav/sidebar,
  search, edit links). `mkdocs.yml` at repo root, `docs_dir: docs` (single source), `site_dir: site`
  (gitignored), `requirements-docs.txt` pinned, GitHub Actions workflow `docs.yml` with
  `actions/setup-python` + `mkdocs build --strict` + `actions/deploy-pages`; no Node anywhere.
- **Site URL:** `https://sfiorini.github.io/TARS-OS/`. Plan updated:
  `docs/plans/2026-12-16-m11-docs-site.md`. MkDocs licence (BSD-2-Clause), mkdocs-material (MIT),
  pymdown-extensions (MIT) to be recorded in `THIRD-PARTY.md` at M11 P3.

## D22 — Owner-present evidence gates postponed to the end as "Owner Training" (M11); milestones renumbered (owner, 2026-12-16)

- The owner-present evidence gates (D18 always-on attempts ≥100/condition + confusers + ≈30 h
  negatives, voice memory/reminder demo, second-speaker calibration, real-pipe >10 s verdict embed,
  S4 continuous-synthesis thermal rerun) are **postponed to the final pre-Phase-2 milestone**, named
  **Owner Training** (owner also called it "user training"). Their harness scripts (`scripts/m5_*.py`,
  names kept as historical label) are already built, approved 2/2 and shipped (former M5 P1/P2);
  the supervised session + passive soak (former P3) and threshold decisions (P4) wait there for the
  owner's explicit "go".
- **Milestones renumbered:** old M6 Accepted-limitations → **M5**; old M7 Motion → **M6**;
  old M8 Skills → **M7**; old M9 MCP → **M8**; old M10 Display & soak → **M9**; old M11
  Documentation & user guide site → **M10**; **M11 Owner Training** (was old M5 P3/P4). Order:
  M4 closed → M5 Accepted-limitations → M6 Motion → M7 Skills → M8 MCP → M9 Display & soak →
  M10 Docs & user guide site (public repo, MIT, MkDocs Material — D21) → M11 Owner Training →
  Phase 2 (Perception) → Phase 3 (Presence & depth). Plans/STATE/design updated.

## D23 — MVP provider scope: local-only TTS/STT, selectable voice profiles; cloud providers are post-MVP (owner, 2026-12-16)

- **MVP is local and fast only:** TTS = Piper (`tars.onnx` / optional `joe` fallback) in `tars-tts`;
  STT = local sherpa-onnx whisper `base.en`. No cloud TTS or cloud STT provider is required for MVP,
  and none blocks an MVP milestone.
- **Voice is user-selectable via voice profiles, and documented.** A *voice profile* selects the
  pipeline's audible character: voice model (shipped Piper voices, drop-in `.onnx`+`.onnx.json`
  supported per D16 addendum), speaker id, and **DSP profile** — `tars` (v5 character chain,
  default), `natural` (transparent), and `classic` (reproduction of the old fork's piper chain:
  Piper default speaker 0 + SoX-style `pitch -50` + mild flanger + peak −3 dBFS, no ring-mod /
  band-limit / heavy compression — the owner's reference "real TARS" voice). Switching is config
  (env/drop-in) now; a **voice-profile selector (authenticated API + minimal UI)** is added to the
  roadmap before documentation (M9 Display & soak scope) and documented in M10. All profile values,
  measurements and limitations are documented.
- **Post-MVP provider expansion (additive, same registry pattern):** Phase 2 adds a second, then third
  provider for TTS (e.g. Fish Audio cloud with reference id — confirmed reachable from the robot with
  the old fork key, 200 OK ~0.6 s PCM streaming; D16 reference-id-only rule), and likewise alternative
  STT providers (cloud and local, Italian via Parakeet), all config/secrets based, never storing
  provider voices/keys in the repo. Nothing about the MVP architecture precludes them: providers are
  registry entries selected by env/config.
- **M11 Owner Training remains the last MVP milestone** (owner-present evidence gates and voice/voice
  profile tuning by ear).

### D14 addendum — implementer model deprecation (observed 2026-12-16)
- `opencode-go/muse-ember-1.1-free` returned HTTP 410 `ModelDeprecated: muse-ember-1.1-free has been
  deprecated. Use muse-ember-1.1 instead.` mid-task. Per D14 the task was switched to the other
  implementer (`antigravity/gemini-4-hydrogen`, xhigh) rather than retrying the failing upstream;
  no partial work was left. Next Ember task should try `pi/opencode-go/muse-ember-1.1` (the
  replacement id) and fall back to Hydrogen if it fails again.

### D14 addendum 2 — Ember successor unavailable; Hydrogen implementing (observed 2026-12-16)
- `pi/opencode-go/muse-ember-1.1` (the successor id named in the 410 message) is **not advertised** by
  the provider (orchestrator_capabilities lists only the deprecated `opencode-go/muse-ember-1.1-free`),
  and `opencode/muse-ember-1.1-free` remains catalogued but the upstream returns 410. Ember is
  therefore unavailable until a working id is published; **Hydrogen implements while the orchestrator
  continues to review with subq-savant** (Hydrogen cannot review its own implementation — the second
  review slot uses subq-savant + the other fallbacks; round-1 cold reviews of implementation work will
  be done by subq-savant and `codex/gpt-6-luna` where subq alone is insufficient).

### D5 addendum — M6 motion assets: fork CC-BY-NC movement data not vendored (orchestrator ruling, 2026-12-16)
- M6 P1 surfaced a D2/D5 conflict: the fork's `movements_defaults.json` is **CC-BY-NC 4.0**, and D5
  forbids vendoring the fork's CC-BY-NC contributions into TARS-OS (MIT). D5 wins (D2's "movement
  JSON data" import clause applies only to permissively-licensed/owner-supplied data).
- Therefore: the 33 migrated fork-derived clips are **removed from the repo** (clearance report kept
  only in this archive: `motion-fork-migration-report.md`); TARS-OS ships **original clean-room MIT
  motions** (`models/motions/`); `scripts/migrate_movements_v1.py` remains a local owner tool that
  converts the owner's own fork data into a gitignored local directory (non-distributed). Servo
  calibration values (`models/tars_servo.toml`) are D2-importable facts and stay.
- Owner may later choose to request fork permission or keep the original MIT motion set; until then
  the local migration is the only path to fork_data clips. Also noted: Ember via `opencode/muse-ember-1.1-free`
  responds correctly (the `pi/opencode-go` id is the deprecated one).

### D14 addendum 3 — working implementer id (observed 2026-12-16)
- `opencode` provider / `opencode/muse-ember-1.1-free` (variant xhigh) works; `pi/opencode-go/muse-ember-1.1-free`
  returns 410 and `opencode-go/muse-ember-1.1` is unadvertised. While Hydrogen's antigravity quota is
  exhausted (~131 h), the implementer is `opencode/muse-ember-1.1-free`; reviewers = subq-savant +
  codex/gpt-6-luna (fallback).

### D14 addendum 4 — free-model crew priority (owner, 2026-12-16; credits low)
- Free models available in `opencode` (and/or `pi`/`opencode-go`), in priority order high→low:
  1 `deepseek-v4.1-flash-free` · 2 `muse-ember-1.1-free` · 3 `hy4-flash-free` ·
  4 `flint-v1.1-free` · 5 `iceman-free` · 6 `mimo-v2.6-flash-free`.
- Crew roles (implementer + 2 blind reviewers) take distinct models walking the list from the top;
  paid models (Astra/Hydrogen/Luna) only on owner request or if the free list is unusable. Historical
  caution retained: deepseek/hy4 stalled on long review payloads; time-box and verify. Recorded in
  global AGENTS.md and STATE §3.

### D14 addendum 5 — free-model probe results (orchestrator, 2026-12-16)
One-line echo probes (variant high where offered): WORKING `opencode/flint-v1.1-free`,
`opencode/iceman-free`, `pi/opencode-go/iceman-contributor-free`, `pi/opencode-go/subq-savant-1.4-free`.
STALLED (no reply, cancelled): `opencode/deepseek-v4.1-flash-free`, `opencode/muse-ember-1.1-free`
(also its M6 P2 task stalled 45 min with no commits — cancelled/reassigned), `opencode/hy4-flash-free`,
`opencode/mimo-v2.6-flash-free`. UNAVAILABLE: `pi/opencode-go/muse-ember-1.1-free` (410); pi does not
advertise opencode-go free deepseek/hy4/flint/mimo. Working crew until further notice: flint + iceman +
subq (+ paid Astra/luna on owner request). M6 P2 dispatched to `opencode/flint-v1.1-free`.

### D14 addendum 6 — subq-savant added to the free-model list (owner, 2026-12-16)
- `subq-savant-1.4-free` (`pi` / `opencode-go`) belongs to the free-model priority list (owner
  addendum; placed at #7 after the six named models; move up on request). Global AGENTS + STATE §3
  updated. Probe confirms it works on `pi` (thinking high).

### D14 addendum 7 — Hydrogen workhorse first in crew priority (owner, 2026-12-16)
- `antigravity/gemini-4-hydrogen` (thought_level xhigh) is the workhorse and takes precedence whenever
  its Antigravity quota is available; when quota-exhausted the free list (deepseek → muse-ember →
  hy4 → flint → iceman → mimo → subq-savant) applies. Recorded in global AGENTS + STATE §3.

### D14 addendum 8 (probe, 2026-12-17) — Hydrogen quota reset / back as workhorse
- `antigravity/gemini-4-hydrogen` (`thought_level: xhigh`) probe returned **OK** (`gemini-4-hydrogen-xhigh`); quota reset. Per the owner's 2026-12-16 reminder, workhorse role reverts to Hydrogen for new tasks (used immediately for voice-02 R1 fixes 4–10). One free (`opencode/iceman-free`) continuation failed mid-run with "Account authentication is unavailable"; prior free run partially landed Fixes 1–3 (`1c9c14c`, `84e4e6f`, `ab98ec4`) and left partial Fix 4; one child returned an unrelated gif-creator payload (ignored).

### D14 addendum 9 (2026-12-17) — Hydrogen probe OK but quota still exhausted; free fallback
- Hydrogen probe (tiny task) answered OK, but the immediate real task failed: "Antigravity quota for this period … Resets in 118h44m48s." So Hydrogen remains unusable until reset (~2026-12-22); do not count a tiny probe as quota available.
- Free probes: `opencode/iceman-free` OK (earlier "Account authentication is unavailable" was transient) and `pi/opencode-go/subq-savant-1.4-free` OK. Voice-02 Fixes 4–10 dispatched to `opencode/iceman-free`.

### D14 addendum 10 (owner, 2026-12-17) — Qwen provider back; new crew
- Development implementer: `qwen_code_1` / `qwen3.8-max(openai)` (`reasoning_effort: xhigh`, `workflow_mode: off`).
- Two blind reviewers: `qwen_code_1` / `qwen4-max(openai)` (`reasoning_effort: xhigh`) and `qwen_code_1` / `deepseek-v4.1-flash-1017(openai)` (`reasoning_effort: max`), distinct models, 2/2 approval protocol unchanged.
- All three probed OK 2026-12-17 on `qwen_code_1` (provider enabled again). Free list + Hydrogen remain fallback; Hydrogen still exhausted (~119 h measured 2026-12-17).

### D24 (owner, 2026-12-17) — Web access milestone inserted (M7 Web access; renumber M7→M8 Skills, M8→M9 MCP, M9→M10 Display & soak, M10→M11 Docs site, M11→M12 Owner Training)
- Owner: TARS has no web access; add it on the **LLM side** — support provider-native web tools (OpenAI- and Anthropic-compatible) when the LLM supports them natively, plus direct OmniRoute web APIs if needed/enabled. OmniRoute's install has search/crawler providers configured. Research and insert a milestone in the MVP plan ASAP.
- Research (live probes 2026-12-17, robot `[llm]` key; OmniRoute mini `/opt/docker/omniroute/build-src`):
  - TARS `llm.py` today: openai-compatible `/chat/completions` + anthropic `/messages` SSE text only; no `tools`, no `tool_calls`/`tool_use`, no Responses provider; THINK_TIMEOUT 15 s.
  - OmniRoute `/v1/models` (TARS key) exposes `auto-fast-free`, `auto-smart-free`, both `tool_calling: true`.
  - Direct APIs with TARS key: `POST /v1/search` → 200 via `firecrawl` (active connections firecrawl/brave-search/tavily-search; combo `web-search-fetch` round-robin); `POST /v1/web/fetch` → 200 (firecrawl; formats markdown/html/links/screenshot; content+links+metadata). Search supports max_results, web/news, time_range, include/exclude domains, country, language.
  - Native/server tools on wires: OpenAI Chat Completions `tools:[{type:"web_search"}]` → 200 streaming; OmniRoute passes native when upstream supports (Gemini googleSearch/Claude/Codex), else converts to `omniroute_web_search` function executed server-side via search connections (hidden loop; client sees content deltas). OpenAI Responses `tools:[{type:"web_search"}]` → 200 streaming (`response.output_text.delta`); `annotations` empty in tested Gemini path; Responses `web_fetch` → HTTP 400 `unsupported_feature` for all targets. Anthropic `tools:[{type:"web_search_20250305","name":"web_search","max_uses":N}]` → 200 streaming; emits text deltas + `server_tool_use` + `web_search_tool_result` (`web_search_result` URLs; blocks arrived after text in tested path). Chat `web_fetch` tool ignored/hallucinated (not reliable).
- Design: new milestone **M7 Web access** inserted after M6 Motion (plan `docs/plans/2026-12-17-m7-web-access.md`): `TARS_WEB_MODE=off|native|direct|auto` + capability declaration; P1 native `web_search` on openai-compatible chat + anthropic messages with tolerant SSE parsers and fail-soft 400 retry; P2 optional OpenAI Responses provider; P3 direct OmniRoute `/search` + `/web/fetch` clients + bounded client tool-call loop (SSRF/URL policy, caps, cancel fence); P4 core/voice integration (timeout/filler/citations/untrusted wrapping/honest failure); P5 live Pi E2E + evidence. Owner choices pending: default mode, default search provider, dedicated key, spoken filler.
- Renumbering (D24): M7 Skills→M8; M8 MCP→M9; M9 Display & soak→M10; M10 Docs site→M11; M11 Owner Training→M12 (still last pre-Phase-2, D22). Plan files renamed `2026-12-16-m10-docs-site.md`→`2026-12-16-m11-docs-site.md`, `2026-12-16-m11-owner-training.md`→`2026-12-16-m12-owner-training.md`; design §17/§18, STATE §1/§6, README/AGENTS/limitations references updated.

### D24 addendum (owner choices, 2026-12-17) — M7 Web access defaults
1. Default `TARS_WEB_MODE=auto`.
2. Search provider order default `firecrawl → brave-search → tavily-search` (fine as default) but **dynamically customizable**: discover providers from OmniRoute (live probe `GET /v1/search` 2026-12-17 returned 20+ provider ids incl. firecrawl, brave-search, tavily-search, exa-search, serper-search, jina-search, …); any provider added to OmniRoute becomes selectable by adding its id to `[web].search_providers` priority list; ordered fallback with logs; fetch providers likewise (`[web].fetch_providers`).
3. Dedicated key: **yes, set separately** — `[web].api_key` is its own required field; may be the same value as `[llm].api_key` but never implicitly inherited; missing when direct APIs needed = startup refusal naming the field.
4. Spoken filler when a web tool is invoked: **yes** — configurable phrase list `[web].filler_phrases`, cached clips, once per turn, cancelled with the turn; hidden server-side loops use a short first-token threshold fallback.
5. Additional wake-word responses: **yes** — replace hardcoded `"Yes?"` with a configurable phrase list (`TARS_TTS_ACK_PHRASES` / `[tts]`), per-phrase cached WAV keyed by voice/speaker/DSP+phrase hash, startup warm, rotation/no-repeat, default `["Yes?"]`, fallback to `["Yes?"]` with log if invalid/empty.
M7 plan packages now P1 native openai/anthropic, P2 Responses provider, P3 direct APIs/discovery/priority/separate key/tool loop, P4 core/voice filler/timeout/citations, P5 configurable wake ack phrases, P6 live Pi verification.

### Memory follow-up (owner report, 2026-12-17) — M3 P5 recall/name fix + M3 P6 tiered memory
- Owner: TARS "does not remember anything, keeps forgetting my name" and "not only the name — we should have a tiered memory system."
- Live DB diagnosis: facts exist (Owner `name=Stefan` from turn 71 STT-garbled "I am Stefan on, not boss.", nickname/cars facts; 160 turns/19 episodes/6 facts) but flat recall never surfaces the name fact (FTS implicit AND misses short fact docs; vec ranks dialogue near-duplicates; alias hop has no Owner alias); local extraction lacks `my name is`/`I'm X`; core prompt carried a `<memory>` block without the name → assistant said "you have not told me your name yet". M3 P5 fix dispatched (isolated worktree, qwen3.8-max): facts-aware recall priority + local identity extraction + prompt test + read-only live DB copy verification.
- M3 P6 plan added `docs/plans/2026-12-17-m3-p6-tiered-memory.md`: T0 Core profile (always-on name/profile/procedural guardrails, never decayed), T1 Semantic facts (entity/relaxed match prioritized), T2 Episodic, T3 Working (history + rolling session summary deduped), T4 Prospective (reminders/open loops), T5 Affective/relationship (relationships API currently unused; salience now, tone Phase 3), consolidation routing + tier-aware API/UI + budgets/latency gates. Design §7.2 layers made concrete; owner choices pending (core fields, tone vs salience, summary policy, guardrail phrases, backfill of `Stefan`).

### D14 addendum 11 (owner, 2026-12-17) — development implementer = codex/gpt-6-luna
- Owner: as implementer (developer) use **`codex` / `gpt-6-luna`** (`reasoningEffort: xhigh`); reviewers remain `qwen4-max(openai)` + `deepseek-v4.1-flash-1017(openai)` (distinct, 2/2 protocol unchanged). qwen3.8-max stays fallback dev.

### D14 addendum 12 (probe, 2026-12-17 19:48 UTC) — Hydrogen still quota-exhausted
- One-line probe returned OK again, but a small bash-tool task failed: "Individual quota reached … Resets in 96h51m2s" → reset at **2026-12-21 20:39 UTC / 14:39 CST**. Continue with codex/gpt-6-luna implementer + qwen4-max/deepseek-v4.1-flash-1017 reviewers until then; re-probe with a tool-using task (not a one-line probe) before switching.

### D14 addendum 13 (2026-12-17) — qwen_code_1 option surface changed
- `qwen_code_1` models now accept only `mode` and `workflow_mode` options; passing `reasoning_effort` is rejected ("Unknown option reasoning_effort; supported options: mode, workflow_mode"). Reviewers run with `options: {"workflow_mode":"off"}` (model defaults reason). Updated global AGENTS.md + STATE §3.

### D24 addendum 2 (owner direction, 2026-12-17) — M7 P3b direct APIs + fetch host policy
- Owner approved direct OmniRoute APIs when needed/enabled (default auto: native web_search + client web_fetch mixed; direct loop web_search/web_fetch; separate [web] key field may equal LLM key but never inherited; robot secrets updated with explicit [web] api_key same value, 0600).
- Fetch host allow/deny controls shipped (`[web] fetch_allow_domains`/`fetch_deny_domains`, env TARS_WEB_FETCH_ALLOW_DOMAINS/TARS_WEB_FETCH_DENY_DOMAINS; IDNA/suffix-safe; deny overrides allow; empty permissive) to close L28/L29 pre-P3b gates; OmniRoute-side DNS/redirect residual documented L28; L31 records chat wire hidden native-search objects not replayable.

### M7 P6 live diagnosis & owner decision (owner, 2026-12-18)
- Live P6 (robot `03eabe9`): wake ack rotation, filler, news web search, URL fetch, failure path passed.
  Two defects found (evidence `M7-P6-live-diagnosis.md`):
  1. **Wake-only spurious turns (fix in progress):** saying only "Hey Tars" seeds the wake phrase via
     the 1.5 s pre-roll into capture; the live tail triggers VAD→GATE→STT, which mishears the wake
     phrase ("8 hours"/"8 cars"/"in cars"/"he does") and, because wake turns bypass the gate, the LLM
     answers it (plus hidden-native filler). Fix: exclude the wake-phrase audio from the seeded
     capture on WAKE turns (keep post-hit/same-breath command audio), with TDD + formal review.
  2. **Wake during TARS speech does not stop playback — owner chose (a) accept/document (this entry).**
     Live recording of the actual `echo_cancel_source` stream shows playback periods dominated by
     AEC residual tonal bursts (peak 0.503 — the ±0.500 AEC ceiling; RMS 0.174/−15 dBFS; dominant
     370/480 Hz; ~16 dB above owner speech RMS 0.028), the exact S1b signature; the shipped
     `OwnerSpotter` yields no candidate near the in-playback attempts (per-second max < −1.0 vs
     threshold 0.0/cutoff 0.75) on both attempts. Same root cause as L1 (barge-in OFF); code path is
     intact (always-on spotter fed every block; reducer's WakeDetected during THINKING/SPEAKING
     tears down + PlayAck). Owner chose **(a) accept and document** as an L1 extension: the owner
     cannot interrupt TARS mid-reply by voice; cancellation while speaking is via authenticated
     `POST /api/tap` (UI tap button is M10). Revisit trigger: AEC/wake-during-playback spike
     (persistent-stream double-talk, raw-mic vs post-AEC KWS, AEC options/level) or hardware change.
     Update TARS-OS `docs/limitations.md` L1 wording + P6 plan/evidence accordingly.


### D14 addendum 14 (owner, 2026-12-18) — implementer back to codex/gpt-6-luna; second reviewer replaced
- **Development implementer for the next round/task: `codex` / `gpt-6-luna` (`reasoningEffort: xhigh`).**
  Do not stop agents already running on older assignments (the M6 P4 run on
  `qwen_code_1` / `glm-5.3(openai)` continues to completion).
- **Blind reviewers (2/2 unchanged):** `qwen_code_1` / `qwen4-max(openai)` (`workflow_mode: off`) and
  **`codex` / `gpt-6.3-astra` (`reasoningEffort: medium`)** — Astra replaces
  `qwen_code_1` / `deepseek-v4.1-flash-1017(openai)` as the second reviewer.
- Fallbacks remain (free list, `qwen_code_1/glm-5.3(openai)`, Hydrogen when quota resets).
- Updated: global `~/.pi/agent/AGENTS.md` crew block, TARS-OS `docs/STATE.md` §3.


### D24 addendum 3 (owner, 2026-12-19) — web auto-mode tool availability fix (P7)
- Owner reported live: TARS answered "web tools unavailable" on some current-information asks
  while news fetch worked. Diagnosis: chat `auto` first round offered native `{"type":"web_search"}`
  + client `web_fetch` only (no callable client `web_search`), and the policy note only stated
  what to say if lookup was unavailable; failing turns had no client tool calls.
- Owner directive: fix plan must be reviewed by `gpt-6.3-astra` (medium) in a loop until approved;
  then usual implementation drill (implementer + two blind reviewers 2/2, deploy, evidence).
- Plan `research/tars-os/plan-web-auto-tools.md` reviewed R1 rejected → R2 APPROVED
  (3 non-blocking notes folded). **D24 amendment (carried in locked plan):** default
  `TARS_WEB_MODE=auto` stays; on OpenAI-compatible chat wire `auto` = client function tools
  `web_search` + `web_fetch` from round 1 (no provider-native chat web_search offered);
  explicit chat `native` remains the native compatibility path; anthropic/openai-responses
  `auto` keep native web_search + client fetch + refusal fallback; direct/off unchanged; startup
  diagnostics report effective capability (chat auto native=False/direct=True); dedicated [web]
  key required when direct tools are effectively enabled. Policy note becomes capability-
  conditional/result-aware. Caps (3 rounds/2 searches/2 fetches), incomplete-call fail-loud,
  provenance, filler, cancellation preserved. Residual: model-dependent plain-text no-tool
  refusal under tool_choice=auto remains (L34), simulated + repeated live acceptance; incomplete
  tool call and cap wording deferred with repro/revisit.
- Implementation queued behind in-flight M6 P5 (shared repo), assigned to `codex/gpt-6-luna`
  (`reasoningEffort: xhigh`); robot `tars-servo` stays stopped/disabled during deploy.


### M6 P6 hardware attempt & owner decisions (owner, 2026-12-19)
- Supervised P6 attempt on `3a803ee` (owner present, robot standing): passed init/doctor 10/10,
  MODE1 AI-loss reset injection auto-repair, clean-stop hardware readback (arms FULL_OFF, legs
  hold, sleep). Failed motion: owner voice gestures (`shrug`, `nod`, `wave`) were jerky and
  `nod` (mask left/right_height + left/right_leg) tipped the standing robot; owner caught it
  before it fell, **no damage**. `tars-servo` exited safety fault 4 shortly after (INA260
  `ScriptFault` reason not logged; likely over-current from strained servos) and clean-stopped;
  unit stopped+disabled, servos de-energised. First-start false fault was caused by orchestrator
  external concurrent INA260 polling (I2C contention), not a product defect — do not poll
  INA260/PCA9685 concurrently with tars-servo.
- Owner decisions: (a) **yes** — redesign our 6 original MIT shipped clips to **arms-only**
  standing gestures (keep leg/height motion reserved for future balanced/docked contexts);
  suggested looking at the old TARS-AI app's movement definitions/runtime as reference (our
  clean-room clips remain MIT; fork CC-BY-NC movement data stays out of the published repo per
  D5 — local migration path only if used at all). (b) Robot undamaged.
- Fix package before P6 retry: log `ServoFault` reason/reading + applied/refused gesture clips;
  arms-only safe clips with gentler pacing (old-app-style intermediate steps/holds, lower
  amplitudes/speeds; provisional v_max/a_max not calibrated yet); standing guard refusing
  leg/height motion in co-speech gestures; tests + 2/2 review; then supervised hardware retest
  with safer posture/one gesture at a time.


### M6 P6 retest + owner tolerance direction (owner, 2026-12-19 ~11:24 CST)
- Arms-only fix `db72092` deployed/retested: `tars-servo` healthy/doctor 10/10; prompt `nod`
  applied (small arm movement, no fault); `greet` right arm applied then tripped **INA260
  OverCurrent 1.505 A > 1.5 A (voltage 12.36 V)** at 1.14 s → exit 4 clean-stop (arms FULL_OFF/
  sleep verified, no Pi brownout/throttle, no damage; owner present). Fault reason logging and
  standing/arms-only guard work.
- Owner decision: **the over-current threshold needs tolerance — 1.505 A vs 1.5 A is "just a
  little" over and should not trip normal arm motion.** Next fix round: configurable/debounced
  over-current safety (tolerance window/hysteresis; e.g. sustained-over-threshold samples and/or
  hard ceiling) with peak current/voltage telemetry for calibration; then supervised retest.
  `tars-servo` stopped+disabled, servos de-energised until retest.


### M6 P7 (owner, 2026-12-19) — Movement CLI + associations + deterministic voice-by-name
- Owner request: terminal CLI like legacy fork to create/test movements, associate to skills/
  prompts ("instructions that if users asks for a particular thing it will do that particular
  movement"), and execute a movement by name when told. Same drill.
- Plan `plan-movements-cli.md` locked after gpt-6.3-astra plan-review loop R1–R5 rejected → R6
  APPROVED (2026-12-19; ledger `review-plan-movements-cli.md`). Scope: deterministic P7 only —
  CLI (`python -m tarsos.motion_cli`: list/show/new/edit/validate/delete/test/associate/
  unassociate/associations), versioned JSON registry `models/motions-user/movements.json`
  (aliases/trigger phrases/instructions/inert skills labels), strict full-utterance grammar on
  raw transcript (no lossy punctuation normalization; negations/questions/hypotheticals rejected;
  registry grammar validation/collision checks), shared shipped+user clip loader with controlled
  reload/stale-revision refusal, source-independent standing guard (all sources arms-only),
  dedicated fully bound interactive movement effect (required request_id—CLI-generated for HTTP,
  core-generated for voice—servo owner session, clip revision, core boot, expiry, confirmation/
  voice authorization), core-owned authenticated IDLE dispatch with correlated owner-health
  status/cancel tombstones/validation-worker acceptance arbitration + shared writer lock,
  wall-clock clips/bounded duration/independent deadline, CLI test default dry-run/--go + final
  de-energisation with mandatory MODE1 sleep readback cleanup report, voice requires both
  global TARS_MOVEMENT_VOICE=1 (default off) and per-movement voice_enabled (default false);
  shipped clips no implicit auth. Deferred: LLM model-directed movement tool + actionable
  instruction catalog to separately reviewed P7b/M8; hot reload; import/merge/reset/prune.
  Preconditions: over-current fix #2 deployed+verified first; deploy de-energised; separate
  owner-present preflight/go before hardware voice tests.


### M6 P8 (owner, 2026-12-19) — Servo tuning + movement sequences authored/tuned from legacy study
- Owner feedback after fix #2 retest ("looked ok"): an isolated arm move trips TARS physically;
  a movement is a sequence involving shoulder rise → leg forward → arm open. Owner directed:
  study how legacy TARS-AI movements were defined, and create a tool to tune servos and
  add/edit/update movements as sequences of different servo moves; dispatch gpt-6.3-astra for
  complete research.
- Research delivered 2026-12-19: `M6-P8-motion-research.md` (gpt-6.3-astra medium; archive).
  Key facts: legacy movement rows (legs + arms arrays, speeds/hold/nested refs; mixed row leg
  group finishes before arm group; no automatic neutral tail), channel/unit mapping
  (PCA ticks vs legacy counts), greeting sequence support-prep → arm joints open in order →
  forearm oscillation → reverse recovery; direction labels conflict with owner description, so
  actual direction must be confirmed under support; Motion v2 already supports ordered
  choreography; P7 locked design is unimplemented and its arms-only eligibility conflicts with
  rehearsal drafts; proposed offline phase editor + quarantined drafts + exclusive supported
  calibration/rehearsal via servo owner, all-source ordinary standing restriction retained,
  clean-room/no CC-BY-NC vendoring. Six open owner decisions recorded in the report.
- No product code changes yet; decisions/plan amendment required before implementation.

### M6 P8 owner decisions (2026-12-19) — upstream pre-built moves + CLI tuning/authoring + voice
Owner answered the six M6 P8 research decisions:
1. **Pre-built moves:** copy the pre-built moves from the upstream fork (`src/movements_defaults.json`,
   settings show each move's servo sequence). The existing clean-room six stay as co-speech clips;
   upstream moves become the playable movement catalog.
2. **Ordering:** address pre-built moves as the **next milestone** and shift everything else (M8
   Skills, M9 MCP, M10 Display & soak, M11 docs site, M12 Owner Training, Phase 2/3) past it.
3. **Support/power:** refer to the upstream fork (`docs/hardware.md` and config: 3S LiPo pack,
   buck ~5–6 V to servo rail via V+ pin, 1000 µF capacitor, INA260 in series, Pi on its own USB-C,
   staged boot movement). The fork has no numeric buck/servo current rating; keep the provisional
   current limits and calibrate from measured current/voltage via the tuning CLI.
4. **Tool surface:** **terminal CLI only now** (movement + servo tuning utility, modelled on the
   upstream command-line workflow as factual reference; no upstream code copied). Adding tuning/
   sequence editing to the web **Studio** is deferred to **Phase 2 (post-MVP, after M12 Owner
   Training)** — defined as the web Studio movement tuning/authoring UI over the same
   core/registry/validation.
5. **Milestone completion:** the movement milestone must include the owner asking TARS (voice) to
   perform any of the defined moves; deterministic strict full-utterance dispatch, not an LLM
   tool-call.
6. **Acceptance:** not supported-rehearsal-only — final acceptance includes real voice-requested
   moves with the robot standing/clear and owner present (staged calibration/support still precedes
   free-standing tests).

**Licence consequence (flagged 2026-12-19):** upstream `movements_defaults.json` is **CC-BY-NC 4.0**
(AtomikSpace dual-licence for some contributions). The copied/compiled movement assets are
derivative upstream-licensed data and must be kept in a segregated, clearly attributed asset set
(own LICENSE/ATTRIBUTION/THIRD-PARTY notice), **not** covered by the MIT project licence; commercial
use of those assets requires upstream/AtomikSpace permission. No upstream module code is copied.

**Owner clarification (2026-12-19):** licence does not need to be checked / is not an issue; use the
upstream fork as inspiration, rewrite all code. Therefore the 33 pre-built moves are re-authored as
TARS-OS Motion v2 clips from the upstream settings (IDs/names/sequences/speeds/holds as factual
reference); no upstream code or verbatim JSON file is vendored and there is no licence gate or
limitation for movement data.

**Plan locked 2026-12-19:** `plan-m6-p8-movements.md` after gpt-6.3-astra plan-review loop
R1–R4 (R4 APPROVED; ledger `review-plan-m6-p8-movements.md`). It supersedes/amends locked
`plan-movements-cli.md` where conflicting. Scope/packages P1–P5: re-authored 33 prebuilt move
catalog (33 base + 18 nonempty arms branches, full sequence fidelity), terminal CLI sequence
editor/registry/approvals, disarmed exclusive servo maintenance/sequence runtime/tuning
calibration/monitoring, voice-by-name execution via reducer current-turn admission, exhaustive
per-movement qualification + owner standing voice acceptance. Defaults stay off (global
TARS_MOVEMENT_VOICE=0, no approvals) until acceptance config + per-move approval. Roadmap order:
M6 P8 next, then M8 Skills, M9 MCP, M10 Display & soak, M11 docs site, M12 Owner Training, then
Phase 2 (includes web Studio movement tuning/sequence UI over the same backend) and Phase 3.


### M6 P8 P1 CLOSED (2026-12-19)
Prebuilt movement catalog + Motion v2 compiler approved 2/2 (Astra R3 APPROVED + one P3 docs
qualification folded; subq-savant fallback R2 APPROVED) at commits `1160cc8`, `3c871c0`,
`fde410d`, `6a84750`. Evidence archive `M6-P8-P1-evidence.md`. Laptop 3,129/7 skipped; Pi
3,124/12; mypy 43; ruff; no hardware/deploy/push. Next package P2 (terminal CLI sequence editor,
registry/associations, quarantine drafts, approval/qualification command surface).


### M6 P8 P2 CLOSED (2026-12-20)
Terminal CLI editor/registry/approvals package approved 2/2 (Astra R4 APPROVED + subq-savant
fallback R4 APPROVED) at `4d9c59b`, `49244c9`, `0e3c48d`, `482e089` (+ docs `d5fb0a1`). Evidence
archive `M6-P8-P2-evidence.md`; P2 record `docs/plans/2026-12-19-m6-p8-p2-cli.md`. Laptop
3,239/7 skipped; Pi 3,234/12; mypy 45; ruff; no hardware/deploy/live. Next package P3 (disarmed
exclusive sequence runtime, arming/lease, tuning/calibration, continuous monitoring + live
evidence recorder). `tars-servo` remains inactive/disabled.


### M6 P8 P4 CLOSED (2026-12-21)
Voice-by-name movement execution approved 2/2 (Astra R5 APPROVED + subq-savant fallback R4
APPROVED) at `f75beea` on `main` (P4 commits `9fc087a`…`f75beea`, docs `8f918cf`). Evidence
archive `M6-P8-P4-evidence.md`; record `docs/plans/2026-12-19-m6-p8-p4-voice.md`. Delivered
deterministic exact-transcript grammar for all 33 moves + user registrations, three independent
gates (catalog / default-off global+per-move voice / physical approval), current-turn admission
before the LLM, core-observed acceptance with a one-use start invocation, ack only after
authoritative servo acceptance, correlated reconciliation, graceful abort/recovery ownership,
replay schema v4 with v3 migration, and L44 (exact-transcript matching: punctuation-free questions
or coincidental aliases can trigger; gated off by default). Laptop 3,528/7 skipped; Pi 3,523/12;
mypy 50; ruff; mutations 14/14. Not deployed; no hardware/live motion. Next: M6 P8 P5 owner-present
hardware qualification (per-movement qualification + approval, standing voice requests);
`tars-servo` remains inactive/disabled until then.


### D14 addendum 15 (owner, 2026-12-22) — subscription/model strategy: new crew with fallback chains
Supersedes addenda 4, 7, 10, 11 and 14 (free-model priority, Hydrogen workhorse, Luna/qwen4/Astra
crew). Review protocol (R1 cold, R2+ fixes only, 2/2) is unchanged.

| Role | Primary | Fallback 1 | Fallback 2 |
|---|---|---|---|
| **Orchestrator** | `claudeAgent` / `claude-opus-5-6` | `codex` / `gpt-6.3-astra` | none: wait for whichever 5-hour/weekly quota resets first |
| **Reviewer 1** | `claudeAgent` / `claude-sonnet-5-6`, `effort: medium` | `antigravity` / `gemini-helium` (Gemini 4 Helium), `thought_level: medium` | `opencode` / `opencode/muse-ember-1.1-free` |
| **Reviewer 2** | `codex` / `gpt-6.2-sol` (†) | `opencode` / `opencode/iceman-free` | `pi` / `tokenrouter/deepseek/deepseek-v4.1-flash-1214-free` |
| **Implementer** | `claudeAgent` / `claude-haiku-5-5`, `effort: high` | `codex` / `gpt-6-luna`, `reasoningEffort: high` | `pi` / `openrouter/tencent/hy4-flash`, `thinking: high` |

- (†) The owner gave no effort for Sol; the catalog default is `low`. Orchestrator default: pass
  `reasoningEffort: medium` explicitly, matching Reviewer 1, unless the owner says otherwise.
- Ids were checked against the provider catalog on 2026-12-22, not probed with a real task.
- **Scheduled revisions (ask the owner, do not switch unasked):**
  - **Sunday 2026-12-27 17:28** (owner-stated time): OpenCode Go subscription (`opencode` and
    `pi/opencode-go`) resets; revise to re-introduce the paid opencode models. Exhausted until then.
  - **2027-01-13 00:00 UTC+8** (= 2027-01-12 16:00 UTC): Qwen subscription resets; revise to
    re-introduce qwen models and relieve Claude and Codex usage. Exhausted until then.
- Walk each role's chain in order; go back to the primary for the next new task once its quota
  returns. Never re-dispatch a running task because a preferred model came back. Outside these
  chains, use another model only when the owner names it.
- **Always pass an explicit `target` and options to `delegate_task`** and verify the returned
  provider/model; an omitted target inherits the parent model.


### M5-G gap milestones (owner, 2026-12-22)
Owner: close the plan-versus-code gaps BEFORE proceeding with M6, as M5-G milestones. Order and scope:
M5-G1 Personality, M5-G2 Emotions, M5-G3 Talking gestures (arming), M5-G4 Live/Config/Character web
pages. M6 P8 P5 waits for all four. Plan: TARS-OS `docs/plans/2026-12-22-m5-gaps.md`. The orchestrator
organizes and owns quality; the crew implements and reviews.


### M5-G D1/D2 (owner, 2026-12-22)
- **D1 session consent: yes, limited.** One confirmed `conversation enable` (default 30, max 240 min) covers
  repeated automatic gestures in that window. Owner's limit: automatic movements in conversation, meaning those
  not explicitly requested by the user, must be "safe/simple" only: "movements like raising both shoulders,
  raising one arm, swing side to side", which are not in "fall danger".
- **D2 approval lifetime: yes.** An approval lasts until its binding changes or it is revoked; 24 h remains
  only the limit between qualification and `approve`. Applies to all movements.
- Neither answer authorizes hardware motion now: G3 is simulation only, and qualification (M6 P8 P5) is
  owner-present.

## 2026-12-22: TARS reply route
- The reply route `auto-fast-free` on the owner's gateway falls back from `gemini-3.5-flash-lite` to a `deepseek-v4.1-flash` endpoint. In 960
  test replies 5 had an advertisement; the only one with a known model came from that endpoint.
- **Owner: do not change it if it does not hurt testing; the owner will fix it later.** Until then agents leave the route alone. Changing the
  route or its models means running the M5-G3 tone acceptance again (plan §3, "Route (A7)").

## 2026-12-22: humor level and body description
- **Humor is about right:** the dials keep their defaults (humor 40, sarcasm 50).
- **Body description: yes.** The owner's robot is the V3 community build (https://github.com/TARS-AI-Community/TARS-AI/wiki/V3), with one temporary
  difference: the Raspberry Pi 5 runs from a power block instead of the battery. Plan amendment A8.

## 2026-12-23: emotion tags
- Both allowed tone acceptance attempts failed (attempt 2: 6 of 49 plain replies tagged with an emotion, limit 10 %; four emotions proven, five needed).
- **Owner: option 1, "good enough".** Use the tags for happy, sad, concerned and amused; curious and excited select no gesture; the 12 % is accepted as
  an exception for the tested model and texts. This does not authorize installing or moving anything. TARS-OS plan amendment A11.

## 2026-12-23: a gesture may start only within one second
- **Owner: "I agree 1 second is good".** A talking gesture that cannot start within one second of its sentence is dropped, not played late.

## 2026-12-25 — Owner decisions after Deploy A

- **Date and time (requirement):** the current system date and time MUST always be sent to the model. Reading for the
  plan: every model request carries the robot's local date, weekday, time and time zone, read from the system clock when
  the request is built, including the follow-up requests after a tool call and the internal memory requests. No switch turns it off.
  It goes in the changing part of the prompt, not the cached prefix. If the clock is not yet synchronised after a cold
  start, the time is still sent and marked as unconfirmed. A test must fail for any request without it.
- **Order:** the owner-present movement tests come before the G4 web pages; the Stop button page is built first.
- **Power for the movement tests:** the Pi has its own official charger; the motors run charger, battery, servos.
- **Found in the owner's first test:** settings by voice, reminders and news/date failed; the conversation fixes are
  proposed to come before G3b part 2c.

## 2026-12-26: the robot is the testbed

- **Owner:** "when we do implementation and/or review, we need to use the robot itself as the testbed. We can do temp installs there and run tests,
  then when we have a milestone complete we install the official from the repo … We cannot afford to develop blindly."
- **How it is applied (orchestrator's reading):** test versions may be installed on TARS temporarily during implementation and review, without a separate go each time.
  The official install stays: approved 2/2, from the repository, at the end of a milestone, with the owner's go.
  A test version lives beside the official one, never over it; robot memory and settings are backed up first and the official version is put back
  after the test. The owner is told when TARS runs a test version.
- **Unchanged:** nothing that moves without the owner present and an explicit go; `tars-servo` stays off in every test install until then.
- **Reason:** the settings sentences passed every test on the Mac and failed about nine times out of ten in the owner's use, because no test used the real microphone,
  room and voice.
