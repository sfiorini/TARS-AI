# M6 P8 — Movement milestone: pre-built moves, terminal tuning/sequence CLI, voice execution

Status: **LOCKED 2026-12-19 after plan review R4 APPROVED by gpt-6.3-astra (medium) — not yet implemented.**
Owner answers 2026-12-19 and licence clarification recorded in `DECISIONS.md` (M6 P8 sections);
research `M6-P8-motion-research.md`; R1 ledger `review-plan-m6-p8-movements.md`. This plan
supersedes/amends locked `plan-movements-cli.md` (P7) where conflicting; P7's registry/reload/
cancellation-tombstone/binding/status/cleanup contracts are retained unless changed here. No product
changes yet; `tars-servo` stays inactive/disabled and servos de-energised.

## 1. Owner decisions and scope

1. Copy/derive the upstream fork's **33 pre-built moves** (`src/movements_defaults.json`: 19
   legs-only + 14 arm-capable; settings give each move's servo sequences) into TARS-OS as the
   playable movement catalog. Existing clean-room six co-speech clips remain.
2. This is the **next milestone**; M8 Skills, M9 MCP, M10 Display & soak, M11 docs site, M12 Owner
   Training and Phase 2/3 shift after it.
3. Support/power follows upstream `docs/hardware.md` (3S LiPo; buck ~5–6 V to PCA9685 V+ pin;
   1000 µF cap; INA260 in series on pack positive; Pi own USB-C; staged boot). Fork has no numeric
   buck/servo current rating: keep provisional limits and calibrate measured current/voltage via
   CLI; 4.0 A hard ceiling stays; no deliberate stall.
4. **Terminal CLI only now** for movement management/tuning/sequence editing (upstream
   `app-movements.py`/`app-servotester.py` are factual reference; clean-room rewrite; no pygame GUI,
   no Node). Web **Studio** movement tuning/sequence UI is deferred to **Phase 2 (post-MVP, after
   M12 Owner Training)**, over the same core/registry/validation/approval backend.
5. Milestone completion includes the owner **asking TARS by voice to perform any defined move**.
6. Final acceptance includes real voice-requested **standing** moves (owner present, area clear/
   secure per hardware rules), not supported-rehearsal only; supported calibration/rehearsal
   precedes standing tests.

**Non-goals:** no web Studio tuning UI now (Phase 2); no LLM tool-call movement execution (deferred
P7b/M8; deterministic grammar only); no upstream module code or verbatim JSON vendored; no Node; no
hardware motion in tests; no new hardware/purchases (D1); no hot reload of an energized servo; no
bulk `import`/`merge`/`reset`/`prune` or `export` in P8 (deferred; see §5).

## 2. Provenance and clean-room basis

- Owner clarification: licence is not a blocker; upstream fork is **inspiration/factual reference**;
  all code is rewritten clean-room. No upstream module code (`module_movementstore.py`,
  `module_servoctl.py`, `app-movements.py`, `app-servotester.py`) is copied.
- The 33 moves are **re-authored** as TARS-OS Motion v2 clips in our own tracked catalog
  (`models/movements/` or `models/motions/prebuilt/`), preserving upstream IDs/display names/
  descriptions and servo sequence/speed/hold semantics as factual settings; no verbatim upstream
  JSON file is vendored. They are project files under MIT (no licence gate/limitation).
- Existing local-only `scripts/migrate_movements_v1.py` remains unchanged.

## 3. Authorization model: catalog vs voice vs physical approval (R1 P0)

Three independent gates; satisfying one never implies another:

1. **Catalog membership** = validated compiled clip exists and loads (all 33 authored moves + user
   clips). Membership alone grants **no live or voice execution**.
2. **Voice opt-in** = per-movement `voice_enabled` (default **false**, including all prebuilt moves)
   plus default-off global `TARS_MOVEMENT_VOICE=0`. Operator may set `voice_enabled` only on
   approved/qualified movements; deployment sets global gate `1` for the acceptance session.
3. **Physical authorization** = explicit operator approval for each live sequence/variant, stored in
   an operator-controlled approval store separate from clips/registry/Studio files, **default
   none**. Approval binds and is keyed to:
   - movement ID + selected variant/branch (`steps` vs `steps_arms`; hardware-selected branch) +
     full expanded trajectory hash (poses/segments/phases/dwells/marks),
   - calibration digest (active TOML revision/hash), reference pose id/hash,
   - effective dials/time-scale/amplitude/emotion TTL snapshot, runtime/library revision and
     servo-owner/runtime schema revision, and operator/approval id + timestamp/evidence reference.
   Changes to any bound item (clip edit, Studio/CLI save, alias/copied doc, calibration activate,
   dials, reference, servo config/library revision) **revoke/invalidate** the approval automatically.
   Approval is per movement+variant; there is no wildcard/name-based/alias-based approval.
   - Unqualified movements are unavailable for ordinary dispatch/voice/co-speech/Studio live
     preview; they are reachable **only** in an explicit secured maintenance session (§6) with
     operator confirmation and no aliases — either (a) supported rehearsal (robot supported), or
     (b) the dedicated one-use operator-authorized **standing qualification operation** (§5/§8)
     run after a successful **full-trajectory** supported rehearsal with matching bound digests.
     Rehearsal and qualification are distinct maintenance operations: each requires its own fresh
     one-use arming + lease bound to that exact operation (§6.2) — the rehearsal lease/token is
     never reused for qualification. The qualification operation is a distinct source/authority
     (not ordinary dispatch/CLI test/voice/Studio/model), has no approval requirement (that would
     be circular), is bound to one request id/session/fresh-lease/movement/variant/full expanded
     trajectory/digests/start/recovery, records qualification evidence on completion, and never
     grants approval itself; only explicit operator `approve` after recorded qualification does.
   - Enforcement is authoritative in the servo owner under the shared writer lock at request
     acceptance (re-hash current clip/approval/calibration/dials/revision; never trust core/CLI
     metadata); core/CLI pre-checks are convenience only. Missing/stale/corrupt/ambiguous approval
     fails closed.
   - Explicit CLI commands: `qualify NAME [--variant base|hardware] [--confirm-standing]`
     (one-use operator-authorized standing qualification under a **fresh qualification-specific**
     armed lease+token after a recorded **full-trajectory** supported rehearsal with matching bound
     digests; no approval needed; not ordinary dispatch), `approve NAME [--variant base|hardware]
     --evidence <note>` (operator only, backed by recorded successful qualification evidence for
     the same bound digests + local confirmation), `revoke NAME [--variant ...]`, `approvals
     [--json]`. No API/web/voice path can qualify or approve; Studio edits/aliases/duplicated
     documents/renames cannot inherit approval or qualification.
   - Automatic co-speech clips are physical sequences too: existing six arms-only clean-room clips
     require approval for live automatic cues in this model (or remain disabled in config); no
     source bypass: `COSPEECH`, `IDLE`, `SKILL`, `MOVEMENT_VOICE`, `CLI`, Studio/test all pass the
     same eligibility+approval gate at servo acceptance. Tests directly attempt bypass via every
     source, alias, copied document, Studio save, stale approval/cache and reject.

## 4. P1 — Pre-built movement catalog (33 moves) + variant/fidelity coverage (R1 P1)

- **Catalog shape:** 33 authored entries. Each entry may contain a **base branch** (`steps`) and an
  **arms branch** (`steps_arms`). Facts pinned from upstream settings:
  - 33 base branches exist; **18 entries have non-empty `steps_arms`** — the 14 `has_arms` entries
    plus four `legs_only` step/walk entries (`step_forward`, `step_backward`, `walk_forward`,
    `walk_backward`; e.g. `step_backward` base 7 rows vs arms 8 rows). Branch selection at runtime
    on D1 hardware (arms present): use non-empty `steps_arms`, else `steps` — **not** the `type`
    label. Both branches of all 18 entries are compiled/authored and tested; all 33 base branches
    are tested; all 33 hardware-selected branches are compiled/validated.
  - Distinguish names/IDs exactly: `left_hi`/`right_hi`, `left_wave_open`/`right_wave_open`,
    `wave_left`/`wave_right` (leg waves), `left_shy_wave`, `left_point`, `left_poke`,
    `left_pezz_dispenser`, `monster`, `happy_dance`, `neutral_legs`, etc. Upstream display names
    and IDs preserved; aliases/triggers are separate registry metadata.
  - Turn-direction mapping for the four turn IDs (`turn_left`, `turn_left_slow`, `turn_right`,
    `turn_right_slow`) follows the upstream `swap_turn_directions` setting; implement explicit
    mapping and pin both config states in tests.
- **Legacy semantics to reproduce (factual, documented in our compiler/tests):**
  - Per step: `null` skips joint; arm `-1` reasserts/holds last commanded target; `0` skips per legacy
    conversion; 1–100 maps nominally `q = 2*(pct-1)/99 - 1` to normalized `[-1,+1]` using
    `models/tars_servo.toml` mapping (pulse min/max, invert, trim/offset), then quantize to PCA ticks
    via the actual config; pin trims/inversion/rounding and the legacy sentinel 50 versus the
    `standing_ready` midpoint.
  - Mixed row: **leg group completes before the arm group starts** in legacy execution; within a
    group channels advance together and shorter trips finish early (unequal-axis completion
    policy); `arm_speed` overrides step speed for the arm group; `hold_time` is a post-step dwell
    (capped at 10 s per legacy validation); `movement` reference composes/replaces the nested row's
    steps inline (cycle detection, bounded expansion, reference resolved against same catalog).
  - Standing/neutral semantics: materialize every joint target state per phase from an authored
    `standing_ready` reference derived from upstream neutral/reset settings and mapped/pinned
    against existing `arms_ready`; neutrals differ where upstream reset vs ready differs — do not
    silently equate them. Define explicit start transition and end recovery (normal recovery returns
    to verified `standing_ready` per movement/phase; recovery is part of the expanded trajectory
    and approval hash).
  - Duration: requested segment time approximates legacy speed (formula documented and tested);
    effective duration = limiter-stretched requested time (current minimum-jerk v_max/a_max from
    config) + group order + authored holds + settle/recovery margin. Using current limits the
    research/R1 calculation gives ~29.5 s for `happy_dance`, ~18.1 s `monster`, ~14.7 s
    `left_pezz_dispenser`; publish a per-move computed duration table and reviewed per-move caps
    (no blanket 10 s interactive cap; absolute safety ceiling e.g. ≤60 s including recovery/settling,
    refused if exceeded; caps recomputed when config/limits change and approval invalidated).
- **Compiler/authoring + tests:** deterministic compile/validate of all 33 base + 18 arms branches
  against independently recorded factual expectations (phase ordering, leg-before-arm split, joint
  values after mapping/trims/quantization, holds, references, selected branch, variant differences,
  durations/caps, recovery). Tests for null/-1/0, arm_speed, hold cap, nested refs, cycles, turn
  swap, name distinctions, range/quantization, quantized limit validity, full mask materialization,
  no out-of-range, provenance note. No upstream code imports/copies; simulated trajectories finite/
  bounded. **Every hardware-selected branch must pass before catalog coverage is claimed.**

## 5. P2 — Terminal CLI: movement/sequence editor, registry, approvals

`python -m tarsos.motion_cli` (terminal-only, stdlib, no GUI; clean-room; upstream
`app-movements.py` workflow is factual reference). Every write atomic/fsync+replace, permissions,
shared writer lock, revision check/no-follow descriptors; validation before write; dry-run default;
never writes on list/show/validate/status.

- Exact command surface (locked scope):
  - `list [--all|--user|--prebuilt] [--json]`, `show <name> [--json]` (human-readable ordered phase/
    step table: servo moves, targets, requested/effective ms, holds, masks, variant/source,
    eligibility, approval/voice status; raw JSON optional).
  - `new <name> [--from <movement>]` (validated user clip/scaffold; prebuilt IDs reserved/immutable),
    `edit <name>` (alias `update`; `$EDITOR` on temp + full validation + atomic save; user only),
    `delete <name> --yes` (user only; registry/approval references refused/handled).
  - `step add|set|insert|remove|move` — sequence authoring without hand-editing JSON: ordered steps
    with joint targets (normalized/percent input validated against config), `move_ms`, `dwell_ms`,
    optional phase label/mark; grouped vs serial steps explicit; duplicate joint assignment refused;
    auto trace preview; persists validated Motion v2 doc.
  - `validate [name] [--trace]` — schema + config-aware limits + duration caps + reference/recovery +
    branch rules + content/ownership; nonzero on errors; writes nothing.
  - `associate <movement> [--alias ...] [--phrase ...] [--instruction ...] [--skill ...]
    [--voice]`, `unassociate ...`, `associations [--json]` — P7 registry semantics; shared registry
    lock/validation; voice opt-in only on qualified movements.
  - `test|play <name>` — dry-run default; complete movement live only if `--go` + explicit secured/
    clear confirmation + **approved** + all P7/P8 live prerequisites; dry-run prints resolved trace,
    durations, cap, approval/binding status.
  - `rehearse <name> [--through <phase>]` — explicit **supported** rehearsal from a checked start
    pose under its own fresh one-use supported-rehearsal arming+lease: robot supported/caught
    (declared in confirmation); with no `--through`, runs the **full expanded trajectory including
    recovery** and records a rehearsal-pass evidence entry bound to movement/variant/full
    trajectory hash/digests for `qualify`; with `--through <phase>`, runs only the validated prefix
    (operator-supplied/validated boundary + independently validated recovery for that prefix) for
    diagnostics/tuning and records **partial rehearsal evidence that is NOT valid as a `qualify`
    prerequisite**. Refuses unknown phase/no validated recovery; runs only in secured maintenance
    session (§6); never promotes approval. Drafts live in a private quarantine directory outside
    all runtime roots (`models/movement-drafts/` or similar, non-discoverable by ordinary dispatch/
    aliases/registry/skills/web/model/voice); Studio cannot grant live access.
  - `qualify <name> [--variant base|hardware] --confirm-standing` — dedicated **one-use
    operator-authorized standing qualification operation**: requires recorded successful
    **full-trajectory** supported rehearsal evidence whose bound movement/variant/trajectory hash/
    calibration/reference/dials/runtime digests match the current qualification request and are
    fresh (stale/mismatched/partial evidence refused); requires a **fresh qualification-specific**
    one-use arming+lease (never the rehearsal token/lease) under which it runs with robot standing/
    area clear/owner present, explicit confirmation, continuous monitoring (§6.4) and verified
    recovery; no approval required and no ordinary/voice dispatch rights; records per-movement
    qualification evidence (request id, phases/emissions/current/voltage/recovery, owner
    observation). A failed/aborted/refused run cannot be approved. It never writes the approval
    store; `approve` consumes the recorded evidence and binds digests. Test the complete transition:
    full supported rehearsal → fresh armed standing qualification → evidence → explicit approve →
    ordinary/voice dispatch; partial rehearsal never authorizes qualification; stale/mismatched
    digests and reused rehearsal lease/token refused; qualification cannot be invoked via voice/
    web/model or without maintenance arming/full rehearsal evidence.
  - `calibrate show|probe|set|stage|activate|rollback` (§6), `arm`/`disarm`/`abort`/`status` (§6),
    `approve`/`revoke`/`approvals` (§3).
  - **Explicitly deferred (not implemented):** `import`, `merge`, `reset`, `prune`, `export`
    (bulk library operations are a future package; user edits/copies via `new/edit/delete`).
- Approval/qualification commands are included here; physical approval requires recorded
  successful standing-qualification evidence for the same bound digests and local confirmation (no
  daemon/web/voice approval; no circular approval requirement for qualification). Tests: CLI
  parser/subprocess, atomic/lock/symlink/no-follow, immutability, step editing/round-trip/invalid
  rejects, registry collisions/dangling/duplicate, full-rehearsal→fresh-lease qualify→approve
  transition, partial-prefix rehearsal evidence rejected for qualification, stale/mismatched
  digests and reused rehearsal lease refused, failed/aborted/unrehearsed qualification cannot
  approve, approval/revocation binding/invalidation, quarantine exclusion, trace output, no
  writes in read commands.

## 6. P3 — Exclusive sequence runtime, maintenance startup, tuning/calibration, monitoring

### 6.1 Exclusive sequence execution mode (R1 P0)

A new dedicated servo-owned **sequence runner** executes movement clips (re-authored prebuilt and
approved user clips) — not the crossfading LayerMixer path:

- **Starting state verified:** before a live sequence/rehearsal, read/confirm commanded start output
  matches `standing_ready`/expected start within tolerance; explicit checked transition to start if
  needed; refuse if unattainable; shaft position remains unobserved (record limitation).
- **Suppress unrelated layers:** no emotion/breath/co-speech/idle/crossfade during sequence or
  recovery; fixed effective settings captured at acceptance (dials/time scale/amplitude/reference/
  frozen approval snapshot); conflicts with any active gesture/effect/emotion refused or terminated
  safely before acceptance.
- **Phase barriers:** ordered phases (each leg group before arm group, dwells, recovery) advance only
  after emitted PCA ticks/commanded output reach the phase target within tolerance **and** a post-
  settle dwell completes; bounded lateness (late frames do not skip phases; exceeded phase deadline
  latches failure); no phase skipping/coalescing; limiter lag accounted for; `requires`/posture
  checked against actual planned trajectory; no crossfade during motion.
- **Three distinct endings:**
  - *Normal recovery:* verify commanded recovery (per-movement authored recovery back to verified
    `standing_ready`/safe pose); complete only after recovery target achieved + settle + readback
    evidence; if recovery blocked/times out → faulted (not completed).
  - *Operator cancel/abort:* graceful bounded recovery from every phase using the independently
    validated recovery for that phase/prefix; if no safe recovery is available from the current phase
    or operator cancel arrives before acceptance → bounded stop/hold per policy; never blindly
    retract support/arm mid-sequence; authenticated abort independent of D18 tap entry.
  - *Emergency fault* (INA260/throttle/watchdog/expiry/process fault): existing safety clean-stop
    (arms FULL_OFF then SLEEP; legs hold; no blind reverse/return through obstruction); report
    faulted, never "completed"; require owner reset/repair.
- **No skipped phases/blocked recovery;** tests: delayed frames, limiter lag, interrupted opening,
  stale callbacks, cancel pre/post acceptance, blocked recovery, late frames, phase timeout,
  fault mid-phase, recovery timeout, shaft-unknown limitation.

### 6.2 Disarmed maintenance startup, arming, lease (R1 P0)

- `tars-servo` service starts **disarmed**: initializes PCA/register owner lock but produces no PWM
  output/energization and publishes `disarmed/active=false`. **Explicit one-use arming operation**
  (authenticated local maintenance request from CLI/core, bound to operator/session/boot/nonce/
  exact planned operation) is required before any PWM output. Each maintenance operation
  (`REHEARSE_FULL`, `REHEARSE_PREFIX`, `QUALIFY_STANDING`, calibration `PROBE`/`RECOVERY`, etc.)
  gets its own fresh one-use arming token + bounded lease; tokens/leases are single-use,
  non-transferable and never reused across operations (notably qualification requires a fresh
  token/lease issued after rehearsal evidence, not the rehearsal lease even within one maintenance
  session). Arming selects **selective energization** (only required joints, nonparticipants
  FULL_OFF) or an independently approved full holding posture; never energize all unspecified
  joints implicitly. Startup itself is disclosed as motion.
- **Bounded operator lease:** exact operation + allowed joints/reference/limits/dials bound to the
  owner session; lease has explicit monotonic expiry, must be renewed by the operator for continued
  maintenance; expiry locally enforced in ServoLoop (stops accepting phases, graceful/emergency
  policy per §6.1, disarms). No indefinite energized inspection.
- **Restart safety:** watchdog timeout, crash, exit, systemd restart, ownership loss or lease expiry
  **cannot re-energize**; any new process starts disarmed and requires fresh one-use arming consent.
  Prevent systemd restart loop from re-energizing; `RestartPreventExitStatus`/unit policy reviewed
  and tested (unit starts disarmed; explicit restart after maintenance requires fresh approval).
- **Exclusive activation lock:** one shared flock covers servo owner initialization/startup AND
  calibration activation/replacement; `calibrate activate/rollback` requires servo stopped/
  disarmed and holds exclusive lock (no race with concurrent service start; fail closed if held);
  compare-and-swap/digest check, atomic fsync+replace, 0600/0700, known-good backup.
- Tests: crash/watchdog/restart never energizes; expired consent; concurrent activation/start;
  selective startup outputs; arming replay/duplicate/stale session; disarmed behavior.

### 6.3 Tuning/calibration CLI contract (R1 P1)

- `calibrate show [--json]`: loaded path/digest, all 10 channels, mapping/side/sign, pulse endpoints,
  invert/offset/trims, normalized travel, current active vs staged calibration, reference/ready
  computed ticks, predicted start output, catalog/clips validity, approval invalidation if changed.
- `calibrate probe <joint> --delta-ticks N`: dry-run default; live requires `--go` + explicit
  secured/clear confirmation + armed lease (§6.2). **Initial probe cap: one effective PCA tick per
  action** inside a pre-approved safe envelope; expansions (up to e.g. 5 ticks) require explicit
  recorded calibration step; reject no-op quantization, range/normalization overflow, cumulative
  drift, multi-joint probe; show commanded vs emitted ticks, timestamped current/voltage from owner
  health, observed direction confirmation separately; short settle deadline then approved return/
  disarm; stop on binding/slip/noise/clearance loss/direction disagreement/current rise; no
  auto-increase through deadband, no sweep to hard stop, no stall.
- **Calibration fields (allowlist):** separate *mapping* (`pulse_min_us`, `pulse_max_us`, `invert`,
  `offset_us`/trim) from *allowed travel* (`norm_min`, `norm_max`/comfort endpoints, per-joint
  `v_max`/`a_max` when reviewed) plus audit metadata (measured sign/observations/comfort notes).
  `calibrate set <joint> <field>=<value>` validates allowlist/range; `stage` writes a complete
  candidate TOML under a staged path (`$TARS_SERVO_CONFIG`-style machine-local path; tracked
  `models/tars_servo.toml` untouched unless owner selects it); `activate`/`rollback` under §6.2
  exclusive lock, revalidate `standing_ready`, every loaded pose/emotion/clip and approval bindings
  including post-offset quantized/inverted limits; **refuse unsafe remapping** (e.g., narrowing that
  invalidates ready or catalog) with clear error; no silent rescale/clamp of stored values. Activation
  invalidates all prior physical approvals; restart only with fresh arming/owner go.

### 6.4 Continuous monitoring/attribution for standing (R1 P1)

- For maintenance and ordinary standing sequences, require **fresh functioning INA260 protection
  continuously from startup through completion/settling**: bounded sample gap (e.g. max allowable
  gap expressed in multiples of the 50 ms sample period; define exact bound in implementation and
  tests, e.g. ≤200 ms), valid non-NaN readings, configured battery mode verified against actual
  supply setup at preflight (fail closed if mismatch/unverified), fail-closed latch on sensor loss,
  three read errors, watchdog repair, or monitoring unwire — no continuing motion on stale/absent
  protection. Session safety counters remain intact; monitoring loss during sequence → emergency
  fault (§6.1).
- **Per-request/phase measurement windows** (additive owner-health/status evidence, schema kept
  backward-compatible or versioned): request id/phase boundaries, sample count, first/last
  timestamps, max sample gap, min voltage, peak and sustained current, plus emitted-tick/settle/
  frame-lateness/throttle/reset indicators; preserve session cumulative counters. If per-request
  attribution is not implementable safely in P8, fallback explicitly defined: one sequence per
  fresh process, baseline startup separately, record pre/post extrema and label cumulative; reject
  missing/contaminated evidence. Calibration and acceptance evidence must be valid (missing or
  contaminated samples invalidate the trial; no threshold increase merely to pass a clip; no
  external concurrent I2C polling).

## 7. P4 — Voice-by-name execution, reducer transitions, safety

- **Grammar (P7 strict, no LLM tool):** raw transcript validated first (reject `?`/`？`, negations,
  questions, hypotheticals, unsupported language; no lossy punctuation normalization); then
  casefold/collapse whitespace + strip at most a single terminal `.`/`!`; accept exact registered
  alias/trigger or bounded generated forms `do [the] <name>`, `play [the] <name>`,
  `perform [the] <name>`, `show me <name>`, `movement <name>` (bounded per P7), covering all 33
  prebuilt names/IDs (e.g. `happy_dance`, `left_pezz_dispenser`, `turn_left_slow`, `wave_left`) and
  user aliases; reject ambiguous/substring/multiple commands; registry grammar validation rejects
  collisions with generated forms.
- **Gates:** global `TARS_MOVEMENT_VOICE` default **0** and per-movement `voice_enabled` default
  **false** (all prebuilt seeded false). Voice dispatch requires both + physical approval (§3);
  owner acceptance config sets global `1` and operator approves each qualified movement. Defaults
  remain off in repo/config templates.
- **Reducer/turn lifecycle (resolves R1 P1):** external CLI/HTTP live admission remains **IDLE-only**
  (`POST /api/movements/play` rejects if not IDLE/single-flight). Voice uses a **separate
  current-turn admission transition**: after `StartThinking`/transcript admission the reducer is in
  THINKING; core matches the transcript once before calling the LLM. On match, it cancels/bypasses
  the LLM path, mints a fully bound interactive request (required request_id, voice authorization
  evidence from current-turn admitted transcript + gates + approval, expected servo session,
  clip/approval/calibration/refs/revisions, core boot, expiry), emits the dedicated bound movement
  effect, **waits for authoritative servo acceptance** (correlated owner-health status under the
  bound session/boot/request-id/expiry; acceptance deadline bounded, e.g. ≤2 s configured), and
  only then enqueues a short deterministic acknowledgment (e.g. "Okay.") through the normal TTS/
  SPEAKING path. Ordering rules: (a) accepted → acknowledgment starts after acceptance; early
  `TtsDone` (ack finished) or missing `TtsDone` never cancels an accepted movement — movement
  ownership persists until verified recovery/fault/abort; (b) refusal/expiry/timeout before
  acceptance → request tombstoned/cancelled, no motion, deterministic spoken refusal (no ack that
  implies success); (c) cancel/tap/wake before acceptance → request tombstoned, no motion/no success
  ack; (d) cancel/abort after acceptance → graceful recovery per §6.1, ownership ends on terminal
  recovery/fault; (e) turn-liveness recheck occurs at acceptance/consumption (already accepted
  request survives reply completion; a cancelled turn before acceptance cancels pending request);
  (f) unexpected/premature `TtsDone` before acceptance is ignored/refused by the turn state machine
  and cannot start acks or dispatch. Precedence rules: first movement turn claims single-flight
  ownership;
  busy → deterministic spoken refusal, no dispatch; tap/wake during active movement do **not**
  neutralise mid-sequence — they are queued/refused as busy unless an authenticated cancel/abort
  request (which uses graceful recovery §6.1) is sent; authenticated abort endpoint exists
  independent of D18 tap enable; follow-up turns while movement active refused busy; automatic
  clause gestures/emotion suppressed for the movement turn and through recovery; movement ownership
  persists after reply/TtsDone until verified recovery (or fault/abort terminal). Tests through the
  real reducer from both wake and tap, reducer invariants, replay, ack ordering, busy/refusal,
  abort priority, stale callbacks, no IDLE-only deadlock.
- **Sources/guards:** co-speech remains arms-only; prebuilt standing sequences allowed only via
  `MOVEMENT_VOICE`/approved `CLI`/maintenance `REHEARSE`/`QUALIFY` sources with full sequence/
  phase/recovery; ordinary dispatch/voice/automatic cues require approval (§3); unapproved
  rehearsal is supported-only and qualification is the explicit maintenance standing path; user
  body clips ordinary dispatch requires explicit approval; no SKILL/Studio/model path bypass;
  same pure eligibility+approval helper used by CLI/core, authoritative at servo acceptance.
- **Tests:** grammar matrix for all 33 prebuilt canonical names/IDs + aliases/verbs/rejections;
  gates/approval/revocation; full reducer state tests from wake/tap; acceptance→ack ordering
  (accepted, refusal/timeout, cancel pre/post acceptance, early/lost TtsDone, liveness recheck,
  busy); status/completion attestation from owner health only; simulated end-to-end all 33
  hardware-selected branches; mutations kill guards/binding/deadline/approval bypasses.

## 8. P5 — Hardware qualification, acceptance, docs/evidence

- **Acceptance criteria locked (R1 P1):**
  - *Simulated:* exhaustive — all 33 prebuilt hardware-selected branches (and both branches of 18
    variants) validate/compile/simulate, voice grammar matches, reducer dispatch/status/recovery
    paths pass; all safety/mutation tests green; implementation reviewed 2/2 per package.
  - *Physical qualification:* **exhaustive per released movement** — each of the 33 hardware-
    selected movements must be individually qualified on hardware and explicitly approved (§3)
    before being released for ordinary standing/voice use. Trial sequence per movement: preflight
    (doctor 10/10 while active, health/session, battery/current mode, all ten channels predicted,
    support/clear area owner-confirmed), supported rehearsal (`rehearse`, robot supported/caught),
    then the dedicated one-use operator-authorized standing qualification operation (`qualify`,
    owner present, standing/area clear, immediate stop/abort, **fresh qualification-specific**
    armed maintenance lease after full-trajectory rehearsal evidence) and explicit operator
    `approve` only after successful recorded qualification; record per movement/
    variant: applied/completed/fault/cancel, phase/emission evidence, current/voltage windows,
    sample counts/gaps, settle/recovery readback, clean-stop proof, owner observation. Unqualified movements remain
    unavailable; if any movement cannot qualify safely, milestone cannot claim "any defined move"
    — explicit owner decision required to exclude/replace it with evidence recorded.
  - *Owner standing voice acceptance:* during the acceptance session, owner asks TARS by voice to
    perform defined moves; each released movement's voice path/dispatch is evidenced; owner confirms
    the observed behavior and that any defined move can be requested (all 33 qualified/released).
  - *Defaults:* repo/config defaults remain global voice gate 0 and no physical approvals; the
    acceptance deploy explicitly sets voice gate 1 and operator approves each qualified movement;
    approval/qualification evidence recorded in archive; clean stop and re-disable `tars-servo`
    after session; no standing body motion claimed without these records.
- **Docs/evidence:** update roadmap to move M6 P8 before M8–M12 (and note Phase 2 Studio deferred);
  update STATE/deployment/limitations (L41/L43 status → resolved/replaced; L42 calibration outcomes;
  L44+ sequence/safety limitations e.g. shaft unobserved, monitoring limits, recovery/fault policy);
  README/AGENTS; archive `M6-P8-evidence.md` + per-move qualification table + review ledgers. Close
  P6/M6 only after all above pass; otherwise record open items.

## 9. Phase 2 future work (defined, not implemented here)

**Phase 2 (post-MVP, after M12 Owner Training) — web Studio movement tuning/sequence UI:**
extend `/studio` to browse/edit user movement sequences, calibration controls, approval/status and
safe rehearsal through the same backend/registry/validation/maintenance/approval contracts; no
independent motor path. Only planned here.

## 10. Delivery/review sequence

1. Plan review gpt-6.3-astra (medium) loop until APPROVED; lock; update design/STATE/README roadmap
   ordering (M6 P8 next; M8–M12/Phase 2/3 after).
2. Packages P1→P5 implemented by delegated implementer (`codex/gpt-6-luna` xhigh per crew) with
   blind reviewers (`qwen_code_1/qwen4-max` fallback `pi/opencode-go/subq-savant-1.4-free` +
   `codex/gpt-6.3-astra` medium), 2/2 per package, delta rounds; no hardware in implementation tasks.
3. Deploy only after 2/2; hardware sessions owner-present separate preflight/go; `tars-servo`
   disabled outside approved sessions; evidence/reviews archived; STATE/docs updated.
4. Then M8 Skills, M9 MCP, M10 Display & soak, M11 docs site, M12 Owner Training, Phase 2 (incl.
   Studio movement UI), Phase 3.

## 11. Resolved decisions (formerly open)

- Physical qualification: **exhaustive per movement** (all 33 hardware-selected branches qualified
  and approved before release; owner voice acceptance covers defined moves). No sampled-only exit.
- Voice defaults: repo defaults off; acceptance explicitly turns global gate on and approves each
  qualified movement; no automatic approval from catalog membership or registry seeding.
- Bulk operations (`import`/`merge`/`reset`/`prune`/`export`) deferred; no hidden implementation.
- Licence: not a gate; re-authored clips, clean-room code.


## 12. Plan approval record

Plan-review loop by gpt-6.3-astra (medium): R1 REJECTED (3 P0 + 5 P1), R2 REJECTED (standing
qualification circular; voice ack ordering), R3 REJECTED (partial rehearsal evidence; exact-
operation lease conflict), R4 **APPROVED**. Ledger `review-plan-m6-p8-movements.md`. Locked
2026-12-19. Implementation packages P1–P5 to follow with 2/2 blind review per package; owner
present for hardware sessions; `tars-servo` stopped/disabled until then.
