# M6 follow-up P7 — Movement CLI, associations, and deterministic voice-by-name execution (DRAFT R6 for Astra plan review)

Status: **SUPERSEDED/AMENDED for M6 P8 scope by `plan-m6-p8-movements.md` (locked 2026-12-19; P1–P5 implement registry/CLI/voice/tuning under the P8 scope); original P7 locked 2026-12-19 after R6 approval by gpt-6.3-astra (medium); not implemented independently.** R6 removes remaining contradictory contracts from R5: worker-exclusive validation (receiver never does disk I/O), single dedicated bound interactive effect everywhere (CLI-generated vs core-generated request_id; GestureCue reserved for co-speech), adopted reload/voice wording with no provisional alternatives. R3 folds plan-review R2 blockers: client-generated request IDs + idempotent cancellation + CLI finally de-energisation; raw-punctuation/prohibited-construction rejection + registration grammar validation; servo-side session/revision/boot/expiry binding with owner-health-only attestation. §7 decisions adopted (health additive status, controlled reload only, versioned JSON registry, global+per-movement voice gates).
Owner request (2026-12-19): terminal CLI like legacy fork to create/test movements and associate
to skills or prompts ("instructions that if users asks for a particular thing it will do that
particular movement"); "if I tell the robot to do a movement by name it executes that. Same
drill…". This revision incorporates Astra plan-review R1 (P0/P1/P2): live-motion safety/abort
contract, strict utterance authorization, servo-correlated status, bounded idle playback,
source-independent standing guard, dedicated trusted IDLE dispatch, user-library publication
semantics, deferring model-directed movement tool to P7b/M8, turn-completion policy, registry/
auth/scope tightening.
Context: `M6-P6-hardware-findings.md`, `M6-P6-fix-evidence.md`, fix #2 (over-current tolerance +
peak telemetry). Legacy `app-movements.py`/`skill_execute_movement.py` inspected as facts only;
no fork code/data copied (D2/D5).

## 1. Current gaps
- No CLI/list/create/edit/validate/test or association registry.
- tars-servo loads only `models/motions` (or `TARS_SERVO_MOTIONS_DIR` override); Studio/CLI
  clips in `models/motions-user` are not playable; no reload/publication or collision policy.
- Core only emits `GestureCue` from the co-speech clause adapter; no by-name/trigger execution
  or registry/instructions/skills metadata.
- No authenticated local command path for CLI test; bus clients may not inject `GestureCue`.
- Standing guard currently COSPEECH-only; SKILL/IDLE paths could bypass leg/height refusal.
- No execution status/acknowledgement from servo; PlayGesture is fire-and-forget.

## 2. Goals / non-goals
**Goals (P7, deterministic only)**
- CLI `python -m tarsos.motion_cli`: list/show/new/edit/validate/delete(user-only)/associate/
  unassociate/associations + test (dry-run default; guarded `--go` live test). Defer
  import/merge/reset/prune (read-only export optional per review).
- Shared validated clip loader (shipped + Studio user root) with collision rules and controlled
  publication to tars-servo; clips authored via Studio or CLI are testable after controlled
  reload/publication (no silent restart of energized service).
- Registry (`models/motions-user/movements.json`, versioned JSON for deterministic stdlib
  round-trip) storing per-clip metadata: aliases/command keys, trigger phrases, instruction
  text, inert skill labels; explicit voice-enabled registrations separated from available clips.
- Deterministic voice-by-name/trigger execution with strict full-utterance grammar (no substring
  matching), turn-scoped dispatch, co-speech suppression for that turn, bounded durations,
  source-independent standing guard, and a **dedicated fully bound core-minted interactive
  movement effect** (all required binding fields; existing reducer `GestureCue` contract
  unchanged and reserved for co-speech).
- Guarded CLI live test through an authenticated core-owned IDLE dispatch with correlated
  servo-owned execution status, bounded lifetime, explicit abort/stop path and fail-closed
  preconditions (servo ownership/health/motion enabled/current monitor functional).
- Instruction + skills association stored/validated and exposed as metadata; model-directed
  natural-language execution (`play_movement` LLM tool) **deferred to P7b/M8** with explicit
  owner note (requires authorization policy, untrusted-retrieval isolation, provider replay/
  cancellation tests).

**Non-goals**
- No LLM tool-call movement execution in P7 (deferred); no prompt-injected actionable tool
  catalog before P7b/M8.
- No leg/height motion while standing in any P7 path (future balanced/docked mode).
- No redo of servo current calibration (fix #2); no auto fault recovery.
- No fork data/code; no Node; no hardware motion in tests.
- No bulk import/merge/reset/prune.

## 3. Design

### 3.1 Clip library loading + publication (review P1)
- Roots: shipped `models/motions` + Studio user root (`models/motions-user`, `TARS_STUDIO_MOTIONS_DIR`
  override) shared by Studio, core, servo, CLI through one root-resolution module (validated
  separation from shipped/servo/migration dirs, symlink-safe no-follow descriptor access).
- `TARS_SERVO_MOTIONS_DIR` remains an exclusive replacement of the default set (user loading
  only if separately enabled in future); default = shipped + user root.
- Reserve shipped identifiers across clips, emotions and poses; reject conflicting user
  documents as whole units with clear diagnostics (never silent override or startup crash);
  deterministic rejection for competing user definitions; invalid user files skipped with
  explicit diagnostics and never half-loaded.
- **Controlled reload only (adopted decision):** tars-servo loads shipped+user library at start;
  CLI/Studio edits are validated off-line; before playback core/CLI computes the validated clip
  revision/hash and compares it to the revision published in owner health/status. If stale, live
  `test` refuses with a clear "reload tars-servo" instruction; the owner stops/starts tars-servo
  via the documented procedure (no auto-restart of an energized service). Hot publication is
  deferred to a later package if wanted. No silent snapshot swap on the 50 Hz loop.
- **Post-enqueue stale-edit detection (shared writer lock + worker-exclusive off-loop check):**
  Studio and CLI writers acquire an exclusive `flock` on a shared motions-user lock file around
  every atomic clip save (and registry/rename). **Only the dedicated off-loop validation worker
  (never the bus-receiver thread)** validates each interactive request at acceptance: it
  acquires a shared lock on the same lock file, resolves the named clip from the current
  shipped+user files on disk, computes its revision/hash, compares against the effect's required
  `clip_revision` and the loaded snapshot revision, retains the shared lock through the atomic
  acceptance critical section (§3.5), then releases; mismatch (including Studio saving B after
  core validated A and before consumption) → refuse with `stale_revision`; lock timeout → fail
  closed refuse. Acceptance of the validated revision then queues playback; no stale content
  executes. Playback binds to the validated revision. Never auto-restart an energized service.

### 3.2 Registry `models/motions-user/movements.json` (review P2)
- Versioned JSON (`schema_version`), strict bounded fields, atomic writes (temp+fsync+replace,
  0600, dir 0700), file/entry/size caps, concurrent-edit lock/revision check; strict CLI
  validation, core fail-soft warning on malformed (no movement triggers). Env
  `TARS_MOVEMENTS_REGISTRY` optional override.
- Structure: `clips`/movement registrations keyed by canonical clip identifier (clip name from
  verified loaded library; document must contain exactly one clip for edit/delete/test-by-name
  unless explicit clip id selects one; ambiguous multi-clip documents refused for destructive
  ops). Entry fields:
  - `description` (short optional)
  - `aliases`: exact command keys (default includes clip name), normalized casefold/whitespace;
  - `trigger_phrases`: exact full-utterance phrases mapped to this movement;
  - `voice_enabled`: bool, **default false — explicit per-movement opt-in required** (CLI
    `associate --voice`/registry); global `TARS_MOVEMENT_VOICE=0` default gate must also be
    enabled; shipped clips receive no implicit authorization; activation requires eligibility;
    CLI documents "available" vs "voice-enabled".
  - `instructions`: bounded prompt/metadata text (stored; not injected as an actionable LLM
    tool in P7; M8/P7b may consume)
  - `skills`: inert validated skill-name labels + lookup API (`movements_for_skill(name)`) until M8;
    no skill runtime here.
- Validation: clip exists in library, unique normalized command keys/phrases across registry
  (ambiguous/duplicate rejected), no dangling references (disabled with diagnostics), eligibility
  check (pure helper: wall-clock, bounded duration, arms-only standing guard, config-aware limits);
  shipped clips can be registered/associated but not edited/deleted.

### 3.3 CLI (`python -m tarsos.motion_cli`)
- `list [--json]` — clips (shipped/user), source, mask, eligibility, registry aliases/triggers/
  instructions/skills/voice_enabled.
- `show <name>` — clip JSON + registry entry.
- `new <name> [--from <clip>]` — arms-only validated v2 scaffold in user root (refuse shipped/
  existing/invalid name); atomic.
- `edit <name>` — $EDITOR on temp; full validation (schema, config-aware, arms-only eligibility,
  bounded wall-clock duration, provisional limits) before atomic save; user clips only.
- `validate [name]` — clips + registry; per-item errors; non-zero; never writes.
- `delete <name>` (user-only; `--yes`; refuse shipped; remove registry entry; refuse ambiguous
  multi-clip document).
- `associate <movement> [--alias ...] [--phrase ...] [--instruction ...] [--skill ...] [--voice]`,
  `unassociate <movement> ...`, `associations [--json]` — validated locked registry edits.
- `test <name>` (alias `play`):
  - **Dry-run by default**; live requires `--go` AND explicit confirmation field/flag that robot
    is secured/clear. No live test if motion disabled, servo not active/healthy, health stale/
    ownership invalid, current monitor unavailable/disabled (INA260 functioning + current
    protection enabled; servo health publishes monitor availability + motion enabled + config),
    clip ineligible, or state not IDLE. Refuse with clear reason.
  - **Client-generated request ID required before dispatch** (UUID minted by CLI, never
    optional). Live path: authenticated loopback HTTP to core (Bearer token + exact configured
    `TARS_ALLOWED_ORIGIN` read from env/protected env file `/etc/tars/web.env`; no redirects/
    proxies; bounded request/timeout; credentials never logged) → core-owned IDLE dispatch
    (see 3.5) → returns request id/outcome; CLI polls correlated owner-health status
    (requested/accepted/refused/completed/cancelled/faulted/timed_out). Status correlated
    required for live test; no 202 unconfirmed mode for live motion (if status unavailable,
    refuse/cancel instead). Lost HTTP response: CLI still knows its request ID and can poll/
    cancel idempotently; cancel before acceptance fences pending request so it never plays.
  - **Cleanup/finally with verifiable de-energisation evidence:** on completion, timeout,
    exception, Ctrl-C or lost transport, CLI sends idempotent cancel for its request id, then
    **de-energises outputs**: invokes `systemctl --user stop tars-servo` (clean-stop arms
    FULL_OFF/legs hold/sleep). Cleanup success is NOT inferred from unit inactive + `stopped`
    health alone: `clean_stop()` records FULL_OFF and SLEEP write errors and then **mandatory post-write
    hardware readback via driver.mode1() verifying MODE1 SLEEP bit set**; the loop publishes a
    terminal **cleanup report** in owner health (`status: stopped`, `cleanup: {ok, errors[],
    full_off_ok, sleep_ok, mode1_readback, readback_ok, owner_session_id, boot_id, timestamp}`)
    tied to the expected owner session/boot; final fault evidence preserved. CLI requires: unit
    inactive, fresh stopped health, matching owner session + boot id, cleanup.ok true, zero
    errors, and **readback_ok true with MODE1 SLEEP confirmed** (mandatory; readback cannot be
    skipped). Missing, stale, mismatched, readback-error/wrong-mode or failed cleanup evidence
    → nonzero exit + explicit "outputs may remain energised — verify/power off" warning and
    documented emergency procedure. Tests inject clean_stop write failures, missing/raising
    mode1 readback, and wrong-mode readback + stale stopped snapshots. No auto fault recovery.
    `--dry-run` prints travel/duration/target joints and refuses legs/height. (Live test leaves
    tars-servo stopped/de-energised; owner explicitly re-enables for another test.)
- Essential scope only: list/show/new/edit/validate/delete/test/associate/unassociate/
  associations (+ optional read-only `export`). Import/merge/reset/prune deferred.

### 3.4 Voice-by-name / deterministic triggers (review P0/P1)
- **Strict full-utterance grammar (no lossy punctuation normalization):** validate the raw
  admitted transcript first: reject question markers (`?`, `？`) and prohibited constructions
  before any normalization — negations (`not`, `no`, `don't/do not`, `never`, `stop`),
  hypotheticals/conditionals (`if`, `when`, `would`, `could`, `maybe`, `later`, `should`),
  question/interrogative openers (`what`, `why`, `how`, `who`, `where`, `does`, `can`, `is`,
  `tell me about`, `explain`), and unsupported surrounding language; only then casefold/collapse
  whitespace and strip at most a single terminal `.`/`!` (kept punctuation evidence checked
  before stripping). Accept only (a) exact registered alias, (b) exact registered trigger
  phrase, (c) explicit generated command forms `do [the] <name>`, `play [the] <name>`,
  `movement <name>` (bounded). No substring/word-boundary search. Reject ambiguous/multiple
  commands; log non-match/near-miss debug.
- **Registry grammar validation:** aliases/trigger_phrases validated against the same grammar
  at registration: forbidden to contain prohibited constructions, question markers, negation/
  hypothetical words; collisions between aliases/triggers and generated command forms
  (e.g. alias `do the wave` vs generated `do the wave`) rejected; normalized command keys unique
  across aliases, triggers and generated forms. Document limitation: punctuation-free STT
  cannot distinguish every spoken question (e.g. "wave" vs "wave?" transcribe identically).
- **Adopted voice gates:** voice execution requires **both** a default-off global activation
  gate (`TARS_MOVEMENT_VOICE=0` default; 1 enables) **and** explicit per-movement opt-in
  (`voice_enabled` false default; CLI `associate --voice`/registry). Shipped clips get no
  implicit authorization; only operator-registered voice_enabled movements can trigger.
  Arms-only eligibility and standing guard enforced by pure helper + mixer authoritative;
  wall-clock clips only; bounded effective duration (flatten after servo config/time scaling;
  cap e.g. 10 s interactive; reject repeats/durations beyond).
- **Turn lifecycle + fully bound voice dispatch:** after StartThinking admission (transcript
  available), core matches once per turn and builds a **fully bound interactive movement
  request** through the same trusted core request builder as CLI: core mints its own required
  `request_id` (UUID), binds expected owner session/revision/core boot/expiry, and records
  voice authorization/`confirmation` evidence derived from the admitted current-turn transcript
  match + global voice gate + per-movement `voice_enabled` opt-in; dispatches the dedicated
  interactive effect (all required binding fields; **no optional identity**, no unbound
  PlayGesture/GestureCue for voice). Existing reducer `GestureCue` contract remains unchanged
  for co-speech only. Per-turn movement ownership; suppress automatic clause gestures/emotion
  for that turn; reply completion does not cancel the explicit movement (bounded clip
  finishes; immediate interruption on barge-in/cancellation/fault/tap/wake/stale callbacks);
  turn liveness rechecked at acceptance/consumption; tests both CLI and voice consumption
  boundaries (missing any binding field rejected), short/long replies, repeated clauses,
  aborted turns, stale callbacks. §4 inventory: dedicated interactive effect fields are all
  required; no optional identity; `GestureCue` reserved for co-speech.
- **Model-directed instructions/conditional prompts deferred to P7b/M8:** registry stores
  `instructions`/`skills` metadata + lookup; no LLM `play_movement` tool/prompt catalog in P7;
  separate plan will define authorization (only explicit current-turn user request, untrusted-
  retrieval isolation, provider replay/cancellation, dedupe, caps). Owner informed.

### 3.5 Trusted core IDLE dispatch + correlated status (review P1)
- Preserve reducer `GestureCue` contract unchanged. Add authenticated core-owned endpoint
  `POST /api/movements/play` (and `POST /api/movements/cancel`, `GET /api/movements/status/{id}`)
  reusing `require_auth`, Origin check, read-only refusal, rate limiting, bounded body.
- Request schema **strictly required**: `{name, request_id, confirmation}` (non-empty valid
  UUID request_id generated by client; missing/malformed → 422 before scheduling; confirmation
  required for live; dry-run not sent to HTTP). Toolless/other paths cannot omit request_id.
  Core validates registry eligibility + wall-clock + arms guard via shared pure helper;
  schedules a dedicated internal task on core event loop;
  immediately before ordered effect enqueue rechecks: IDLE state (not THINKING/SPEAKING/
  LISTENING/GATING/FOLLOW_UP/ATTENDING), no reminder active, motion enabled, servo readiness/
  health fresh with current monitor functional, single-flight ownership; reject busy with 409;
  expire stale requests; cancel on tap/wake/turn start/disconnect/shutdown.
- **Required request binding at consumption (one dedicated effect everywhere):** every
  interactive request (CLI live test or voice command) uses the **dedicated interactive-
  movement effect** carrying all required fields — no optional interactive binding fields and
  no extended/unbound `PlayGesture`/`GestureCue` for interactive motion: `request_id` (required;
  **CLI/HTTP: UUID generated by the CLI client** before dispatch; **voice: UUID generated by the
  core trusted request builder**), expected `servo_owner_session_id`, validated `clip_revision`
  (hash), `core_boot_generation`, `confirmation` (CLI explicit live confirmation field; voice
  authorization evidence from current-turn admitted transcript match + global gate +
  per-movement opt-in, per §3.4), and absolute monotonic expiry deadline. Missing or malformed
  any binding field → rejected before scheduling/consumption (tests at HTTP and effect
  boundaries). Legacy co-speech `PlayGesture`/`GestureCue` contract unchanged for co-speech
  only. Core
  fills expected servo owner session from validated owner health/lock metadata and current
  validated library revision. Servo at acceptance rechecks: its own owner session matches,
  loaded library revision matches (stale reload/edit → refuse), core boot generation matches
  current `~/.local/state/tars/boot-generation`/state (mismatch → refuse), not expired (delayed
  delivery → refuse). Recheck expiry during playback; independent deadline neutralizes on
  expiry. Do not synthesize a conversational turn; no bus-supplied cue/movement request accepted.
- **Servo-owned status (attestation only from owner-published health):** tars-servo runtime
  tracks request id → requested/accepted/refused/completed/cancelled/faulted/timed_out with
  bounded retained terminal outcomes (e.g., last N=16 requests) and **additive owner-health JSON
  fields** updated atomically (schema stays 1; doctor ignores/additive validated; retains final
  fault evidence across clean shutdown). Core HTTP status returns validated status only after
  checking health ownership/session/boot/freshness; bus events are NOT used for attestation
  (forged status with matching session id ignored). Live CLI test requires correlated status;
  no unconfirmed 202 path for live motion.
- **Idempotent cancellation/fencing with explicit ordering/acceptance boundary:** core keeps a
  bounded TTL **cancel tombstone set** (retained for unknown *and* pending request IDs through
  the request/retry lifetime): cancel-before-registration fences that ID so a later play with it
  never dispatches; `POST /api/movements/cancel` with request id fences pending requests,
  cancels active ones via an ordered trusted cancel effect, idempotent for duplicates/retries.
  **Servo ingestion vs validation separation + atomic acceptance arbitration:** the servo bus
  receiver thread only **ingests** effects in FIFO order into separate state/queues and never
  blocks on disk validation: cancel effects are applied immediately to the cancel tombstone
  set (under lock); interactive play effects are handed to a dedicated **off-loop validation
  worker** (shared-lock + current-file revision hash/eligibility as below). Acceptance is an
  atomic critical section (shared lock/mutex): if cancel tombstone present or cancel state
  updated before acceptance → drop request, never play, terminal `cancelled`; else submit to
  the loop runtime; if cancel arrives after submission/acceptance, bounded neutralisation
  (return-to-neutral/stop gesture) and terminal `cancelled`. The loop never performs disk I/O.
  Tests use real FIFO delivery with validation deliberately blocked: play ingested → cancel
  delivered and processed while validation blocked → validation completes → acceptance sees
  tombstone and refuses (never plays); reverse ordering acceptance-wins → bounded
  neutralisation; plus cancel-before-play-registration and duplicate cancels.
- **Standing guard source-independent:** `LayerMixer.play_gesture` refuses leg/height gestures
  for ALL sources (COSPEECH, SKILL, IDLE, CLI/test) while standing; `set_emotion_by_name`
  refuses body-joint deltas for all sources; posture/requires/calibration unchanged; P7 API
  accepts named clips only (no caller-controlled source/emotion/timing/amplitude/joints); same
  pure eligibility check used by CLI validate, registry activation, core dispatch; mixer
  authoritative runtime check. Tests direct SKILL bypass attempts and mixed arm/body docs.
- **Independent duration deadline:** servo runtime enforces monotonic deadline for each
  movement request (effective flattened duration + margin, bounded start cap) and neutralizes
  on expiry; wall-clock clips only for P7; audio-clock clips not eligible for interactive
  movement; tests frozen sample clock, oversized repeats, duration expansion, cancellation.

## 4. Files expected
- New `src/tarsos/motion_cli.py` (argparse stdlib; pure imports), `motion_registry.py` (registry
  load/validate/atomic/lock, lookup API), `motion_eligibility.py` shared pure checks,
  `motion_loader.py` shared roots/combined loading/snapshot revision; web endpoints in
  `web.py`/core; `servo_main.py` guarded runtime dispatch/status/reload/deadline; `mixer.py`
  source-independent guard; `core.py` deterministic trigger matcher + turn ownership +
  suppress clause gesture + HTTP dispatch + trusted voice request builder; domain dedicated
  interactive movement effect with all-required binding fields (no optional identity; CLI-
  generated UUID for HTTP/CLI, core-generated UUID for voice; `GestureCue` reserved for
  co-speech); health/status fields; docs/deployment/limitations/STATE.
- Tests new + updated; simulated I2C/servo; no hardware.

## 5. Tests + mutation gates (review P0/P1/P2 requirements)
- Request contract: missing/malformed `request_id` or missing `confirmation` rejected 422 at
  HTTP before scheduling; missing any interactive-effect binding field rejected at consumption;
  legacy co-speech PlayGesture unaffected.
- Cleanup evidence: inject FULL_OFF/SLEEP write failures and stale/mismatched stopped snapshots
  → CLI exits nonzero with unverified-output warning; success requires matching session/boot,
  cleanup.ok, zero errors, readback verification.
- Cancellation ordering/acceptance fence: real FIFO delivery with validation worker blocked
  (play ingested → cancel processed while validation blocked → validation completes →
  acceptance refuses, never plays); reverse ordering acceptance wins → bounded neutralisation +
  cancelled status; cancel-before-play-registration tombstone; duplicate cancels idempotent.
- Mandatory readback: missing/raising mode1 readback and wrong-mode readback → CLI nonzero +
  unverified-output warning; success requires readback_ok + MODE1 SLEEP confirmed.
- Voice dispatch binding: core-minted UUID + voice authorization/confirmation + all binding
  fields on interactive effect; missing binding rejected at voice consumption boundary; no
  unbound PlayGesture/GestureCue for voice; reducer GestureCue contract unchanged for
  co-speech.
- Post-enqueue stale-edit: Studio/CLI saves revision B between core validation A and servo
  acceptance without reload/restart → acceptance refuses stale_revision (shared lock + off-loop
  current-file hash); lock timeout fail closed; no stale playback.
- Live-test preconditions: health stale/ownership invalid/motion disabled/INA260 unavailable/
  current protection disabled/servo inactive/not IDLE/busy → refuse; `--go` confirmation
  required; default dry-run; monitor loss before/during playback → fault/refusal; interrupted
  HTTP request/lost response with client request id → cancel/poll; cancel before acceptance
  fences pending; concurrent retries idempotent; cancellation transport failure → emergency
  stop + verification; CLI `finally` de-energises (systemctl stop + health `stopped`/unit
  inactive verified); shutdown cancellation; bounded lifetime; no claim of playback without
  accepted/completed owner-health status.
- Punctuation/authorization: `wave?`/`wave ？` rejected before normalization; registered
  negation/question triggers rejected at registry validation; alias `do the wave` collision
  with generated form rejected; forbidden constructions rejected; punctuation-free STT
  question limitation documented/tested.
- Request binding at consumption: restart/reload between enqueue and consumption → refuse;
  mismatched servo session / clip revision / core boot / expired deadline → refuse; delayed
  delivery rejected; forged bus status ignored (owner-health only); terminal status retention
  bounded; final fault evidence preserved.
- Authorization grammar: exact alias/trigger/command forms accepted; negation, questions,
  hypotheticals, incidental mentions, unmatched surrounding language, ambiguous/multiple
  commands rejected; voice_enabled default false; substring-matching mutation killed.
- Turn lifecycle: dispatch once after StartThinking; suppress co-speech gesture/emotion that
  turn; clip finishes despite short reply; interruption on barge-in/cancel/fault; stale
  callback/turn fence; one per turn; tests across reply lengths.
- Standing guard source-independent: SKILL/IDLE/CLI/test gestures with leg/height masks refused;
  emotion body deltas refused all sources; mixed documents validated; no bypass via custom dirs.
- Library/reload: shipped+user loading, shipped reserved, conflicting user doc rejected whole,
  deterministic rejection, controlled reload/stale-revision refusal (no hot publication in P7),
  after restart unavailable/stale revisions are refused with clear diagnostics (no in-memory
  old-snapshot retention across restart), revision binding rejects stale playback;
  symlink/no-follow; no energized restart.
- Core dispatch: authenticated/Origin/read-only/rate; busy 409; IDLE/reminder/servo checks;
  cancel on tap/wake/turn start/disconnect/shutdown; bus GestureCue / bus movement requests
  rejected; reducer fence unchanged; no synthetic turn.
- Servo status: request-id outcomes requested/accepted/refused/completed/cancelled/faulted/
  timed_out; session/health validation; forged/unmatched status ignored.
- Registry/CLI: strict schema/bounds/canonical IDs/unique command keys/dangling disable/skills
  inert lookup; atomic locked writes/concurrent edit; CLI new/edit/validate/delete user-only/
  list/show/show associations; path/symlink safety; no heavy imports; no hardware in tests.
- Duration bounds: wall-clock-only; effective flattened duration cap; independent deadline
  neutralizes; frozen clock/repeats tests.
- Targeted mutations per Astra list: bus/late cues rejected; SKILL body/emotion guards; negated
  mention no movement; missing monitoring/stale servo/motion disabled fail closed; frozen
  clock/expired requests no active gesture; concurrent edits can't substitute unvalidated clip;
  auth/single-flight/interruption enforced.
- Suites full laptop + Pi scratch; mypy strict; ruff.

## 6. Docs / rollout / owner gates
- deployment: CLI usage/token/origin file/loopback/registry schema+example/auth/confirm/live-test
  abort; shared loader/reload semantics; health/status fields; environment/import/merge deferred;
  voice execution disabled by default until supervised activation.
- limitations: standing arms-only all sources (leg/height reserved for future balanced/docked);
  model-directed instruction execution deferred to P7b/M8; deterministic command grammar limited
  to exact registered forms; audio-clock clips ineligible for interactive movement; registry
  operator data gitignored/backed up; CLI live test requires servo healthy + functioning current
  monitor and always de-energises in finally; no auto fault recovery; punctuation-free STT
  cannot distinguish every spoken question (limitation documented); hot reload deferred
  (controlled reload/stale-revision refusal); model-directed LLM tool deferred to P7b/M8.
- M6 plan/STATE; `preserve models/motions-user` in every rsync (already in §5).
- Preconditions: over-current fix #2 reviewed/deployed/supervised-verified before P7 hardware
  testing; deployment de-energised (`tars-servo` stopped/disabled), voice execution disabled by
  default until owner activates with separate owner-present preflight + explicit go.
- Rollout: 2/2 review (Astra + fallback reviewer while qwen4 quota exhausted), deploy, evidence
  `M6-P7-evidence.md`, supervised owner tests: CLI list/new/edit/validate/test (arms-only), voice
  by name ("wave"/"do the wave"), trigger phrase with `--voice`, instruction/skill metadata
  stored/displayed (no LLM execution yet), abort test.
- P7b/M8 future: model-directed `play_movement` tool + actionable instruction catalog with
  explicit authorization policy, untrusted-retrieval isolation, current-turn provenance, caps,
  provider replay/cancellation tests.

## 7. Resolutions (R2 decisions + R3/R4/R5 blockers, adopted in R6)
1. Status channel: additive owner-health JSON fields, bounded retained terminal outcomes,
   non-optional request id on effect; correlated status required for live CLI tests; final fault
   evidence preserved across clean shutdown.
2. Reload: controlled reload with stale-revision refusal for initial release; hot publication
   deferred unless later package proves immutable off-loop atomic replacement.
3. Registry: versioned JSON with deterministic stdlib serialization (approved).
4. Voice: default-off global activation gate (`TARS_MOVEMENT_VOICE=0`) **and** explicit
   per-movement `voice_enabled` opt-in; shipped clips no implicit authorization.
5. R3–R6 blockers closed: mandatory request_id/confirmation + all binding fields on one
   dedicated interactive effect; mandatory post-write MODE1 SLEEP readback + cleanup report
   (errors/session/boot) for de-energisation evidence; cancel tombstones + non-blocking
   ingestion/validation worker + atomic acceptance arbitration (worker-exclusive disk
   validation; real FIFO path with validation blocked); shared motions-user writer lock held
   through atomic acceptance + off-loop current-file revision hash; fully bound voice dispatch
   via core-minted request_id + voice authorization/confirmation (no unbound GestureCue/
   PlayGesture for voice; GestureCue reserved for co-speech); wording states adopted controlled
   reload + voice gates with no provisional alternatives.


## 8. Plan approval record
Plan review loop (gpt-6.3-astra medium) R1–R5 rejected (safety/authorization/lifecycle/
publication/binding/cancellation/de-energisation/wording), R6 **APPROVED** with one non-blocking
P3 folded (reload test expectation: after restart no old-snapshot retention; diagnostics +
refusal of unavailable/stale revisions). Review ledger: `review-plan-movements-cli.md`.
