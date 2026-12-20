# M6 P8 P2 — Terminal CLI, movement registry, approvals (CLOSED 2/2)

Plan: `plan-m6-p8-movements.md` §3–§5/§11 (locked after Astra R4 APPROVED). Commits in
`~/Projects/TARS-OS` local main: `4d9c59b` initial; `49244c9` R1 merged fixes; `0e3c48d` R2 fixes;
`482e089` R3 stale-calibration fix; docs `d5fb0a1` rsync excludes; P2 record
`docs/plans/2026-12-19-m6-p8-p2-cli.md`. No hardware/I2C/service/deploy/push/live; `tars-servo`
remains inactive/disabled and servos de-energised. Local main pushed at closure.

## Delivered
- `python -m tarsos.motion_cli` terminal-only stdlib CLI: `list/show/new [--from] [--quarantine]/
  edit(update)/delete/step add|set|insert|remove|move/validate [--trace]/associate/unassociate/
  associations/approve/revoke/approvals/draft list|delete`, dry-run `test|play`, offline
  pre-checks for `rehearse/qualify/calibrate/arm/disarm/abort/status`. Live maintenance commands
  fail closed pending P3 (no fake success/evidence/hardware).
- `src/tarsos/movement_store.py`: user clip store (`models/movements-user/`, registry
  `registry.json`), quarantined drafts (`models/movement-drafts/`), shipped immutable catalog
  (`models/movements/catalog.json`, seed registry `models/movements/registry.json` with 33 entries,
  no stored aliases, voice off), approval store (`~/.local/state/tars/movement-approvals.json`),
  evidence store (`~/.local/state/tars/movement-evidence.json`), shared writer lock
  (`models/movements-user/.movement-writer.lock`); env overrides documented.
- Three independent gates: catalog membership ≠ voice opt-in (global `TARS_MOVEMENT_VOICE=0`,
  per-move voice_enabled false default; enabling requires valid approval) ≠ physical approval
  (default none; operator-only; bound to movement/variant/selected branch/document+expanded
  trajectory hashes/calibration/reference/dials/library+servo schema revisions/evidence; any
  bound change auto-stales; stale calibration binding rejected in `approval_status` and
  `is_dispatchable`). Approval requires fresh successful full-trajectory standing qualification
  evidence with matching binding, preceded by chronological successful full supported rehearsal
  with a distinct one-use lease/token; partial-prefix/stale/reversed/duplicate/reused/test-artifact
  evidence rejected; whole-store evidence structural/uniqueness validation on every read/replace;
  historical evidence stays loadable but current calibration required for active checks/appends.
- Telemetry evidence coverage: >=3 strictly-increasing samples, first ≤200 ms after start, last
  ≤200 ms before finish, internal gaps ≤200 ms, summary vs samples consistency; recovery pose
  independently checked against calibrated P1 standing pose (user docs cannot define recovery).
- Registry/associations: validated merged shipped+operator view; complete P7 prohibited voice
  grammar (questions/negations/hypotheticals/openers); normalized uniqueness/collisions; aliases/
  trigger phrases/instructions/inert skills; operator override/suppression semantics; stale voice
  entries can be disabled; delete allowed after all variants revoked with evidence-consumption
  retained/no authorization inheritance.
- Quarantine: drafts private dir with list/delete, 100-file cap, per-file invalid isolation, scan
  capped; discovered drafts/copied files blocked using provenance (unrelated ordinary scaffolds
  allowed); no promote/rename path; ordinary loaders/aliases/registry/voice exclude.
- Editor/store security: shared common writer lock held across dependent read→validation→
  revision→replace (user save/delete/case collisions/registry/approvals/evidence); atomic
  fsync+replace, 0600/0700, no-follow/regular-file checks/size caps/duplicate-key/non-finite
  rejection; storage roots protect shipped `models/motions`, `motions-user`, `motions-local`,
  `movements` unconditionally plus `TARS_SERVO_MOTIONS_DIR`/`TARS_STUDIO_MOTIONS_DIR` overrides
  (symmetric containment, no chmod on rejection); step editor preserves reference/requires/
  recovery poses, recursive repeat blocks, distinct group IDs per expanded repeat iteration,
  collision-safe serial IDs; CLI percent uses shared legacy 1–100 mapping `2(pct-1)/99-1`;
  deferred bulk import/merge/reset/prune/export remains omitted.
- Canonical rsync commands/rules updated with `models/movements-user` + `models/movement-drafts`
  (STATE/AGENTS/README/deployment; deploy-doc tests assert).
- Tests: positive synthetic full supported rehearsal→standing qualification (fresh lease/token)→
  approve→approval_status→dispatch; single-fault negatives (partial rehearsal/prefix, reversed/
  failed chronology, mismatched/stale digests incl. 15 µs calibration change, duplicate identity/
  credential reuse, failed/empty recovery/telemetry/review, boundary gaps, expiry, revocation,
  replay, test artifact, partial/empty binding, copied draft, wrong percent, repeat edits);
  failed writes assert no file; deploy docs test. Mutations killed across rounds (9 + 4 + 2 +
  independent reviewer checks incl. full_trajectory guard, approval binding, recovery pose, lock,
  uniqueness, grammar, quarantine, serial/repeat, telemetry boundary, calibration exemption).

## Reviews
- R1: Astra REJECTED (7 P1/6 P2), subq-savant REJECTED (1 P1/6 P2/3 P3) — ledgers
  `review-m6p8-p2-r1-{astra,subq}.md`.
- R2 delta: Astra REJECTED (2 P1/1 P2: boundary telemetry, recalibration blocked fresh evidence,
  repeated serial collapse), subq **APPROVED** (one P3 shipped-root union) — `-r2-*.md`.
- R3 delta: Astra REJECTED (1 P1 stale calibration binding active approval), subq **APPROVED** —
  `-r3-*.md`.
- R4 delta: Astra **APPROVED**, subq **APPROVED** — `-r4-*.md`.

## Verification (orchestrator-reproduced final `482e089`)
- Focused movement-store 101 passed; movement/CLI/store/catalog/deploy/Studio 202 passed
  (implementer); docs deploy 31 passed.
- Laptop full **3,239 passed / 7 skipped**; Pi scratch full **3,234 / 12 skipped**; strict mypy
  **45 files**; ruff clean. (One earlier P2 R2 laptop run hit unrelated timing flake
  `test_motion_p4_e2e::test_reply_clauses_gesture_the_servo_end_to_end`; passed immediately isolated
  and in all later full runs.)
- No hardware/I2C/service/deploy/live calls; `tars-servo` inactive/disabled, servos de-energised.

## Next
M6 P8 P3 — disarmed exclusive sequence runtime, one-use arming/lease, tuning/calibration live CLI,
continuous monitoring/per-request attribution + live evidence recorder.
