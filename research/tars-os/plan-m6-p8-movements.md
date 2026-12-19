# M6 P8 — Movement milestone: upstream pre-built moves, terminal tuning/sequence CLI, voice execution

Status: **DRAFT R1 for gpt-6.3-astra plan review — not locked, not implemented.**
Owner answers 2026-12-19 recorded in `DECISIONS.md` (M6 P8 owner decisions). Research:
`M6-P8-motion-research.md`. This plan supersedes/amends locked `plan-movements-cli.md` (P7) wherever
they conflict (leg/height standing sequences, upstream catalog, CLI tuning); P7's registry,
controlled reload, cancellation/status/cleanup and voice authorization contracts are retained
unless explicitly changed here. No product code changes yet. `tars-servo` stays inactive/disabled.

## 1. Owner decisions and scope

1. **Copy upstream pre-built moves** (`src/movements_defaults.json`, 33 entries: 19 legs-only +
   14 arm-capable with arms variants; each row's leg/arm servo sequence, speed/hold/nested refs)
   into TARS-OS as the movement catalog. Clean-room six `models/motions/*.motion.json` remain
   available as co-speech clips.
2. This is the **next milestone**; M8 Skills, M9 MCP, M10 Display & soak, M11 docs site, M12 Owner
   Training and Phase 2/3 shift after it.
3. Support/power follows upstream fork `docs/hardware.md` (3S LiPo, buck 5–6 V to PCA9685 V+ pin,
   1000 µF capacitor, INA260 in series on pack positive, Pi own USB-C supply, staged boot motion).
   Fork states no numeric buck/servo current rating: current/voltage limits remain provisional
   until calibrated by the tuning CLI; 4.0 A hard ceiling stays, no deliberate stall.
4. **Terminal CLI only now** for movement management + servo tuning/sequence editing (modelled on
   upstream `app-movements.py` workflow as factual reference; clean-room implementation; no pygame
   GUI, no Node). **Web Studio movement tuning/sequence UI is deferred to Phase 2 (post-MVP, after
   M12 Owner Training)**, built over the same backend/registry/validation defined here.
5. Milestone completion includes the owner **asking TARS by voice to perform any defined move**.
6. Final acceptance includes **real voice-requested moves** (standing, clear, owner present), not
   supported-rehearsal only; supported calibration/rehearsal steps still precede standing tests.

**Non-goals:** no web Studio tuning UI now (Phase 2); no LLM planned-tool movement execution (still
deferred to M8/P7b unless the deterministic by-name grammar is later extended by separate review);
no upstream module code copy; no Node; no hardware motion in tests; no new hardware/purchases (D1);
no hot reload of an energized servo; no multi-robot/remote tuning.

## 2. Licence and clean-room constraints (must ship with P1)

- Upstream `movements_defaults.json` and all converted/compiled clips derived from it are
  **CC-BY-NC 4.0** (upstream/AtomikSpace contributions; preserve attribution and licence file).
  Store them in a segregated directory outside the MIT `models/motions/` directory, e.g.
  `models/movements-upstream/` with `LICENSE`/`ATTRIBUTION.md` and `movements_defaults.json` as the
  source of truth; generated v2 clips (if committed) live only there with a derivative notice.
  TARS-OS MIT code is not affected; commercial use of these assets requires upstream/AtomikSpace
  permission. Add `THIRD-PARTY.md` + `docs/limitations.md` entry and keep default deploy rsync
  includes them (unlike gitignored `models/motions-local` local-only migrations).
- **No upstream code copied** (`module_movementstore.py`, `module_servoctl.py`, `app-movements.py`,
  `app-servotester.py` are factual reference only). Our compiler/runtime/tool use our own Python.
- Existing `scripts/migrate_movements_v1.py` local-only migration remains unchanged for owner local
  data; P1 adds a separately reviewed, deterministic compiler for the committed upstream asset set.

## 3. P1 — Upstream catalog import + Motion v2 compiler/runtime support

- **Assets:** add upstream `movements_defaults.json` (version 1, 33 entries) under
  `models/movements-upstream/` with licence/attribution; record source commit/checksum.
- **Deterministic compiler** (pure Python `src/tarsos/movement_compile.py` or motion module):
  convert each upstream entry to our validated Motion v2 representation in memory (or cached
  validated files under the upstream dir) with faithful ordering:
  - Per row, legacy mixed leg+arm step semantics: leg group completes before arm group starts
    (research §1); split into ordered segments (leg phase then arm phase), then `hold_time` dwell.
  - Target semantics: null skips, `-1` arm reasserts last command, `0` skip as legacy conversion,
    1–100 maps to normalized `[-1, +1]` using `models/tars_servo.toml` joint limits; arm `arm_speed`
    override applied; `movement` references inline with cycle detection/bounded expansion.
  - Materialize full joint state per phase from a defined standing reference (`standing_ready`,
    derived from upstream neutral/reset config and mapped/pinned against `arms_ready`), so each
    movement is deterministic regardless of previous pose; mixed arms variant selection: use
    `steps_arms` when present (arm hardware present per D1), `steps` variant retained/selectable for
    tests or explicit CLI variant flag; preserve descriptions/names/IDs (canonical IDs from upstream,
    display names/aliases).
  - Requested duration approximation documented (leg/arm speed → ms, hold→dwell); runtime v_max/
    a_max limiter still stretches; reject unconvertible/excessively long clips with clear errors.
  - Per-move `requires`/mask metadata: full standing moves mark standing/power/preconditions; no
    co-speech arms-only guard bypass; a movement is either in the upstream standing catalog (full
    sequence validated) or user-authored with explicit validation.
- **Library/loading:** extend P7 shared root model to ship MIT co-speech clips + read-only upstream
  catalog + user clips (`models/motions-user`); upstream ids cannot be overwritten by user files
  (reserved namespace), collisions rejected whole; list/show labels source+licence. Shipped upstream
  movement entries are immutable; edit-as-copy (`new --from`) creates user clip.
- **Tests:** all 33 compile deterministically; row-order/leg-before-arm pins sampled across
  representative entries (right/left wave, greet, bow, walk_forward, neutral_legs, monster,
  happy_dance, nested refs if any); null/-1/0/arm_speed/hold/reference resolution; full 10-joint
  materialized states; no out-of-range; bounded durations/masks; attribution/licence presence;
  no upstream module imports/copies; simulated trajectories finite/bounded.
- **Exit:** reviewer 2/2; all 33 validate/compile; tests green; licence/attribution complete.

## 4. P2 — Terminal CLI: movement sequence editor/manager + associations

`python -m tarsos.motion_cli` (terminal-only, stdlib, no GUI; extend P7 CLI; upstream
`app-movements.py` workflow is factual reference). All writes atomic/locked, validated; dry-run
default; machine-readable `--json` where useful; no live hardware implied by editing.

- Movement commands:
  - `list [--all|--user|--upstream] [--json]`, `show <name|id>` (human-readable phase/segment table:
    ordered servo moves, targets, requested/effective ms, holds, masks, source/licence, eligibility,
    registry/voice status; raw JSON optional).
  - `new <name> [--from <movement>]` (user clip; validated scaffold / copy-as-user; shipped/upstream
    ids immutable), `edit <name>` ($EDITOR on temp + full validation + atomic save; user only),
    `update` alias of edit; `delete <name> --yes` (user only; registry references handled/refused).
  - Sequence authoring without hand-editing JSON: `step add|set|insert|remove|move` (ordered steps:
    select joints/pose/target normalized values, move_ms, dwell_ms, optional phase label/mark; grouped
    simultaneous targets vs serial steps explicit; target range checked against config; auto-preview
    trace). `validate [name] [--trace]` (schema + config-aware limits + duration + standing/catalog
    rules; nonzero on error; never writes).
  - `import <file>` / `export <name|--all>` optionally for user/library backups (all-or-nothing
    validation, collision policy; if included must not overwrite upstream/clean-room without
    explicit copy flag); `reset`/`prune` only user restore semantics if reviewed; otherwise list as
    deferred. (Owner asked add/edit/update; keep scope to list/show/new/edit/update/delete/step/
    validate/test/import-export if implementation fits; explicitly state deferred commands.)
- Registry/associations (per P7 §3.2): `associate`/`unassociate`/`associations` for aliases, trigger
  phrases, instructions, inert skill labels, voice_enabled. Upstream catalog names/aliases seeded
  from upstream IDs/names/descriptions; user edits validated; associations remain metadata until
  voice execution consumes them (P4).
- Eligibility label in CLI (`arms-only` co-speech vs `standing-catalog` upstream vs `unassigned user
  standing motion requiring validation`) so editing never silently enables body motion.
- Tests: CLI subprocess/parser tests; atomic/lock/symlink/no-follow; shipped/upstream immutability;
  step editing round-trips, invalid rejects before write; trace deterministic; registry duplicate/
  dangling/collision; no writes in list/show/validate; cleanup temp files.
- **Exit:** reviewer 2/2; user can create/edit/update/validate movement sequences from terminal;
  upstream/clean-room remain read-only; tests/mutations green.

## 5. P3 — Servo tuning CLI + calibration persistence (terminal, owner-present)

Extend CLI with `calibrate` / `probe` (modelled on upstream servo-tester functionality as factual
reference; no raw I2C duplicate of `tars-servo`, no concurrent I2C polling):

- `calibrate show [joint]` — loaded config/path/digest, all 10 channels, side/mapping/sign, pulse
  endpoints, invert/offset, normalized bounds, current calibration revision, predicted start ticks,
  ready/pose references; staged vs active.
- `calibrate probe <joint> --delta-ticks N` (or bounded normalized increment): dry-run default;
  live requires `--go` + explicit secured/clear confirmation + authenticated core/servo maintenance
  path. Single approved signed increment per action (initially tiny bounded envelope, rejected no-op/
  overflow/cumulative drift); returns commanded/emitted ticks, timestamped current/voltage from
  owner health, predicted vs observed direction (operator confirms observed direction/clearance).
  No sweep to hard stops, no auto-increasing through deadband, no deliberate stall; stop on binding/
  slip/noise/clearance loss/current rise; bounded settle then approved return/disarm.
- `calibrate set <joint> <field>=<value>` / `calibrate save [--message]`: stage a full validated
  machine-local TOML (narrowed safe bounds, trims, measured direction/comfort notes) with audit
  metadata; `calibrate activate` / `calibrate rollback` only while `tars-servo` is stopped and
  de-energised, compare-and-swap/digest check, atomic fsync+replace, permissions, previous known-
  good copy. Revalidate `arms_ready`/standing reference, every loaded pose/emotion/clip, and
  quantized/inverted limits; refuse unsafe remapping. Restart only with fresh owner go; driver
  process remains the sole I2C/PCA owner.
- **Maintenance/session contract:** reuse P7 bound request_id/session/boot/revision/expiry,
  authenticated local HTTP/core IDLE dispatch, cancellation tombstones, deadline, abort, cleanup
  report, mandatory MODE1 SLEEP readback + arms FULL_OFF + preserved leg registers; supported/
  secured posture preflight (all ten channels disclosed, startup itself is motion; prefer selective
  startup with nonparticipating outputs FULL_OFF if needed; never assume unpowered joint held);
  suppress ordinary cues/emotion/breath; latch failure/gaps; no indefinite energized inspection.
  Core/watchdog/timeout/lost health/health stale → inhibit further steps; fault must not blindly
  reverse into obstruction; stop in `finally`; software cannot guarantee disarm after dead process.
- **Tests:** virtual clock/simulated transport/health; stale health, missing INA, sensor loss,
  threshold/hard trip, competing owner, watchdog reset, blocked validator+cancel, disconnect/replay,
  dead lease/phase timeout, write/readback failure, misleading stopped status; calibration
  validate/activate/rollback and pose invalidation; mutations kill guard/binding/deadline/cleanup.
- **Exit:** reviewer 2/2; simulated tuning/calibration/cleanup contracts green; owner-present
  supported calibration procedure documented and ready.

## 6. P4 — Voice-by-name execution + full movement dispatch/safety

- **Voice grammar (deterministic, strict full-utterance, no LLM tool):** canonical movement IDs,
  display names, aliases and registry trigger phrases from upstream catalog + user registry.
  Accept bounded optional polite verbs (`do`, `perform`, `play`, `show me`, `make`) + canonical
  name/alias/phrase; casefold/whitespace normalization only; reject negation/questions/hypotheticals/
  substring/ambiguous matches; normalize selected deterministic acks. No prompt-injected catalog
  until separately reviewed P7b/M8. Global voice gate `TARS_MOVEMENT_VOICE` enabled for this
  milestone's owner acceptance (shipped config default documented; per-move `voice_enabled` true
  for upstream prebuilt catalog, user moves default false unless `--voice`).
- **Turn path:** understand the command on the user transcript; core owns dispatch, suppresses
  co-speech gesture cues for that turn, replies with a short deterministic confirmation (or agreed
  ack) and emits a bound `PlayMovement`/interactive effect with core-minted request id to servo;
  only from IDLE/no active movement/no pending turn; correlated acceptance/refusal/completion/fault
  status; movement runs to completion (bounded duration caps), then returns to defined neutral/
  standing recovery; new voice/tap movement requests while active refused with clear spoken reply;
  authenticated `POST /api/tap`/cancel semantics defined and tested (no hazard).
- **Standing guard change:** co-speech remains arms-only. Upstream prebuilt movements are allowed to
  drive leg/height/arms **only as complete validated compiled sequences** from `standing_ready`
  with full target materialization; no arbitrary body clip may be triggered by voice/user source
  without eligibility validation and (for user body clips) explicit CLI validation/approval.
  Remove any reliance on SKILL hack; source-independent checks; verify servo/LayerMixer/limiter
  path with full sequences; startup/end posture consistent with upstream neutral.
- **Hardware safety:** existing INA260 debounce/hard ceiling/throttle/watchdog/clean-stop remain;
  calibrate via P3; no concurrent I2C polling; `tars-servo` enable only owner-present; bounded
  clip duration; abort/cancel path; no auto-restart exit 4/5.
- **Tests:** grammar matrix (all 33 upstream canonical names/aliases, optional verbs, rejects
  negations/questions/unknown/ambiguous/substrings), permission gate and user `voice_enabled`
  default, IDLE-only dispatch, busy refusal, status/completion/fault/cancel, co-speech suppression,
  tap/cancel behavior, body-motion eligibility/guard, full compiled trajectories simulate bounds,
  core/reducer replay/invariants.
- **Exit:** reviewer 2/2; simulated voice command → bound dispatch → servo status → completion for
  all 33 upstream movements + user clips; safety tests/mutations green.

## 7. P5 — Hardware verification, owner acceptance, docs/evidence

- Preflight (owner present, robot secured/supported then standing per accepted plan): deploy code +
  upstream assets + calibration; verify doctor 10/10, owner health, MODEL/PCA; no concurrent polling;
  supported/safe first run for CLI tuning (one axis/prefix at a time) and representative gestures.
- Owner-present standing acceptance: owner asks TARS by voice to perform defined moves; record
  each requested move, applied/completed status, current/voltage peak/min, emitted-tick/frame
  timing, any refusal/fault/clean-stop/readback; first verify categories and all moves playable;
  physical checks per owner's risk tolerance (clear area/support as owner directs; no free-standing
  claim without owner's explicit go). Owner confirms "any defined move" voice requests complete.
- Update `docs/STATE.md`/roadmap (M6 P8 closes P6/M6; M8+ shift), `docs/deployment.md` (upstream
  licence asset dir, CLI commands, calibration/voice config, current motion status), `docs/
  limitations.md` (replace L41/L43 status, L44+ for upstream CC-BY-NC assets/sequence safety if
  needed; L42 calibration outcome), README/AGENTS/THIRD-PARTY/ATTRIBUTION, plan status; archive
  `M6-P8-evidence.md` + review ledgers.
- **Exit:** reviewer 2/2; owner voice acceptance recorded for defined moves incl. actual requests;
  clean stop/servos disabled after session; all docs/licence notices updated; M6 closed and other
  milestones re-ordered in STATE/design.

## 8. Phase 2 future work (defined, not in this milestone)

**Phase 2 (post-MVP, after M12 Owner Training) — web Studio movement tuning/authoring UI:**
extend `/studio` to list upstream/user movements, edit ordered step/phase timelines + calibration
controls + safe rehearsal through the same core/registry/validation/maintenance backend and
authorization contracts; no independent motor path. Only planned here; no implementation until
Phase 2 review.

## 9. Review / delivery sequence

1. Plan review by `gpt-6.3-astra` (medium) loop until APPROVED; lock plan; update design/STATE
   roadmap ordering (M6 P8 before M8–M12).
2. Implement packages P1→P5 with crew per global rules: implementer `codex/gpt-6-luna` (xhigh),
   blind reviewers `qwen_code_1/qwen4-max` (fallback `pi/opencode-go/subq-savant-1.4-free`) +
   `codex/gpt-6.3-astra` (medium); 2/2 approval per package; no hardware in implementation tasks.
3. Deploy only after 2/2; hardware sessions owner-present with separate preflight/go; keep
   `tars-servo` disabled outside approved sessions. Record evidence/reviews in archive and update
   STATE/limitations/readme/licence docs.
4. Post-milestone: M8 Skills, M9 MCP, M10 Display & soak, M11 Documentation/site, M12 Owner Training,
   Phase 2 (incl. Studio movement UI), Phase 3.

## 10. Open items to settle during review (do not invent)

- Confirm exact upstream asset check/licence notice (CC-BY-NC 4.0 + AtomikSpace attribution) and
  whether owner can/will provide permission for MIT/commercial relicensing; until then treat as
  segregated non-MIT assets.
- Confirm whether all 33 upstream moves (including walkers/turns) must be physically tested
  standing for acceptance, or simulated/dry-run validation + owner-requested physical moves;
  plan requires the owner be able to ask TARS by voice for any defined move and all be validated.
- Confirm default `TARS_MOVEMENT_VOICE` / prebuilt `voice_enabled` deployment values (owner wants
  voice requests working; user-created defaults remain off).
