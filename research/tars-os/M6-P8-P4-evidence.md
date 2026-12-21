# M6 P8 P4 — Voice-by-name movement execution (CLOSED 2/2)

Plan: `plan-m6-p8-movements.md` §7 (locked after Astra plan-review R4 APPROVED). Product record:
`docs/plans/2026-12-19-m6-p8-p4-voice.md`. Worktrees: `m6-p8-p4-voice` (branch
`codex/m6-p8-p4-voice`) and `m6-p8-p4-voice-r2` (branch `codex/m6-p8-p4-voice-r2`), based on
`df9da49`. **Laptop- and Pi-simulated only**: no hardware, I2C, service start, deployment, robot
action or live motion; `tars-servo` remains inactive/disabled and servos de-energised. Not deployed;
physical acceptance is P5.

## Commits (TARS-OS)
- `9fc087a`, `e3f35bb`, `3639806`, `1407b52`, `2e3c879`, `2566850` — initial P4 implementation.
- `c1e0a58`, `cebdbab` — R1 fixes (prepare → core-observed acceptance → start handshake before PWM;
  disconnect clears pending authorization; one-use core transcript authorization; correlated
  terminal fault + bounded reconciliation; full rejection grammar on aliases/compounds; shared owner
  readiness; integrated 33-branch path + mutation suite; fence release after terminal voice; bounded
  liveness escape; deadline final-read; shared `TARS_VOICE_ACCEPTANCE_DEADLINE_S`; request cleanup).
- `7311d72` — R2 fixes (one-use `AuthorizeVoiceMovementStart` commitment; atomic disconnect/commit
  protections; owner pre-run expiry cleanup + watchdog with correlated `faulted`; start-failure
  reconciliation; grammar/compound checks; first-active-frame phase timing
  (`SequenceRunner.start_on_first_observation`); end-to-end servo-exit coverage).
- `5dfd43f` — orchestrator-found post-abort race: acceptance on the final re-read must also start the
  owner; regression forces acceptance on the post-abort read.
- `458fec7`, `e68ff2a` — Pi-only test-clock fixes (`_IntegratedClock` advances servo virtual time
  only from the servo loop; core/owner deadlines on real monotonic; relative expiries computed after
  fixture setup). No product deadline relaxed.
- `2f7f187` — binds voice starts and core reconciliation to the request id (ownership/deadline checks
  before acceptance, `voice_expires_at + VOICE_START_GRACE_S` start deadline, reconciliation keyed to
  the same request).
- `f75beea` — generic maintenance `run` may not execute `VOICE_PLAY`; the shared `_run` boundary
  requires an opaque one-use `voice_start_invocation_token` minted only in `voice_start` after the
  core commitment is consumed, matched under the owner lock and cleared on consumption.
- `8f918cf` (docs) — STATE/README/AGENTS/limitations P4 closure + **L44**.

## Delivered behaviour
- **Deterministic grammar** (no LLM tool): raw transcript validated first (question markers,
  negations, hypotheticals, interrogative openers/auxiliaries, compound commands, partial names,
  ambiguous matches refused), then casefold/whitespace collapse and at most one terminal `.`/`!`
  removal; exact alias/trigger or bounded generated forms only; registration rejects the same
  constructions in aliases/trigger phrases; covers all 33 prebuilt moves and user registrations.
- **Three independent gates**: catalog membership ≠ voice opt-in (global `TARS_MOVEMENT_VOICE=0`
  default plus per-movement `voice_enabled=false` default) ≠ physical approval (default none).
- **Turn lifecycle**: current-turn voice admission after the admitted transcript and before the LLM;
  a fully bound request (request id, session, boot, revision, expiry, voice authorization evidence);
  core-observed acceptance, then a one-use start invocation; ack only after authoritative servo
  acceptance; movement ownership persists through reply completion until verified recovery; busy
  refusal; authenticated abort; bounded reconciliation of accepted-but-never-running requests;
  no IDLE-only deadlock; automatic clause gestures suppressed for the movement turn and recovery.
- **Replay schema v4** with v3 migration for the new voice-movement events.
- **L44 recorded**: exact-transcript matching means a punctuation-free question or an unrelated
  phrase equal to an enabled alias can start that movement; gated off by default and unreachable
  without per-movement approval.

## Reviews (2/2)
- R1: Astra **REJECTED** (3 P0/4 P1), subq **REJECTED** (1 P1/3 P2/2 P3) — `review-m6p8-p4-r1-*`.
- R2: Astra **REJECTED** (2 P0/2 P1/1 P2), subq **REJECTED** (1 P2/2 P3) — `review-m6p8-p4-r2-*`.
- R3: Astra **REJECTED** (1 P0/1 P1), subq **APPROVED** — `review-m6p8-p4-r3-*`.
- R4: Astra **REJECTED** (1 P1 generic-`run` race) — `review-m6p8-p4-r4-astra.md`.
- R5/R4 delta: Astra **APPROVED** (`review-m6p8-p4-r5-astra.md`), subq **APPROVED**
  (`review-m6p8-p4-r4-subq.md`).

## Verification (final tree `f75beea` + docs `8f918cf`)
- Laptop full suite **3,528 passed / 7 skipped** (301.8 s); Pi scratch full suite **3,523 / 12**
  (421.4 s) with `--timeout=30`; strict mypy **50 files**; ruff clean; `git diff --check` clean.
- Focused `tests/test_maintenance_owner.py tests/test_voice_movement_core.py`: 143 passed (Astra and
  subq each re-ran focused suites independently).
- Mutation suite **14/14 killed**, including "post-abort acceptance starts the owner", the
  full-trajectory commitment guards, and the generic-`run` invocation binding.
- Flakes seen and dispositioned: one concurrent focused run failed `left_hi`
  (`phase deadline exceeded: start_to_standing_ready`) and Pi failed `turn_left_slow`; both were
  test-clock coupling (virtual clock advanced by owner/core waits, not the servo loop) and were
  fixed in the fixture at `458fec7`/`e68ff2a` — no product deadline was relaxed, and the integrated
  branch tests pass on both platforms.

## Next
**M6 P8 P5** — owner-present hardware qualification: preflight, supported calibration/rehearsal,
per-movement standing qualification + explicit approval for all 33 hardware-selected branches, owner
standing voice requests, docs/evidence, M6 closure. `tars-servo` stays disabled until that session.
