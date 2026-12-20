# M6 P8 P1 — Prebuilt movement catalog + Motion v2 compiler (CLOSED 2/2)

Plan: `plan-m6-p8-movements.md` (locked 2026-12-19 after Astra plan-review R4 APPROVED).
Scope: re-authored 33 prebuilt moves from upstream settings (clean-room; no upstream code or
verbatim JSON), deterministic Motion v2 compilation/validation, 33 base + 18 nonempty arms
branches, hardware branch selection, turn swap, full sequence fidelity, legal quantized start,
recovery, duration/caps, shared library namespacing, load-time validation. No runtime/CLI/voice/
approval/hardware paths in P1.

## Commits (`~/Projects/TARS-OS` main)
- `1160cc8` — initial catalog/compiler/tests/P1 record.
- `3c871c0` — R1 Astra fixes: executable per-joint timing (`joint_ms`, `sample_joint`), shared
  dimensionally correct travel-time math + regenerated durations/caps, quantized legal start,
  nested hardware/turn-swap recursion, 51-branch independent fidelity fixture, reject cap >60 s.
- `fde410d` — R2 Astra fix: `ClipScheduler.value()` uses per-joint timing; existing clips without
  `joint_ms` keep shared timing.
- `6a84750` — R3 fallback fixes: clip/pose namespacing per movement+branch (all 51/33 docs share
  one MotionLibrary), `requires: ["quantized_start"]` matching evaluated start, bounded
  `MovementCatalog.validate()` aggregating 84 compile attempts and wired fail-closed in loader,
  README config-source wording; P3 doc qualification for standing-pose early error.

## Reviews
- Astra R1 REJECTED (3 P1: unequal-axis metadata only, unit errors, initial quantized ref bypass;
  4 P2: nested branch/swap, weak fidelity tests, cap truncation) — ledger
  `review-m6p8-p1-r1-astra.md`.
- subq-savant fallback R1 on `1160cc8` REJECTED (2 P2: shared MotionLibrary collisions,
  completion_ms 1000×; 4 P3: nested swap, requires/start, lazy validation, README) — ledger
  `review-m6p8-p1-r1-subq.md`. First fallback reviewer was cancelled after its own probe script
  hung in an unbounded float loop; relaunched with bounded-command rules.
- Astra R2 REJECTED (P1 `ClipScheduler` still shared duration) — `review-m6p8-p1-r2-astra.md`.
- Astra R3 **APPROVED** (scheduler + deltas pass; P3 standing-pose early error doc qualified).
- subq-savant R2 **APPROVED** — all six R1 findings verified resolved independently (84 compile
  attempts ~60 ms, narrowed calibration 24 errors: 8 base/8 arms/8 hardware across 8 movements;
  full suite 3136 collected, no failures; 0 mismatches re-derived fixture over 51 branches).

## Final verification (orchestrator-reproduced unless noted)
- `6a84750` + docs: laptop full **3,129 passed / 7 skipped**; Pi scratch **3,124 / 12**; strict
  mypy **43 files**; ruff clean; Pi scratch synced with documented excludes. (With doc P3 only,
  tests unchanged; implementer focused 123/1 skip; later subq/Astra collect 3136 incl. fixtures.)
- Durations (tracked `tars_servo.toml`): `happy_dance` 30.190 s / cap 38,738 ms; `monster`
  20.781 s / 26,977 ms; `left_pezz_dispenser` 15.427 s / 20,284 ms; all 33 ≤60 s caps. Scale 2.8
  `happy_dance` effective 47.738 s / uncapped 60,672 ms rejected (no truncation).
- Pezz row 005 intermediate sample: left_main 0.0352 reaches target at ~5.681 ms nominal; forearm
  1.9857 nominal 173.278 ms; at 131.056 ms scheduler == flattened sampler (`left_main`
  0.997265664891; old shared 0.962895172831); left_forearm -0.947661899811.
- Mutations killed across rounds: R1 7? (implementer) + R2 3 + R3 4; reviewers independently
  killed/verified ordering/speed/trim/branch/cap/timing mutations.
- Provenance: catalog re-authored in own positional schema (`models/movements/catalog.json`),
  compiles to Motion v2; no upstream module code or verbatim JSON file vendored; licence not a
  blocker per owner; 33 base + 18 nonempty arms branches; all 33 rows verified from upstream
  settings (697 authored rows matched).
- No hardware/I2C/service/deploy/push/live calls; `tars-servo` remains inactive/disabled and
  servos de-energised. P1 grants no live/voice/approval rights.

## Next
M6 P8 P2 — terminal CLI: movement/sequence editor, registry/associations, quarantine drafts,
approval/revocation/qualification command surface.
