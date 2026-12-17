# M3 P6 P4 — Procedural tier + affective/relationship tier (CLOSED 2/2, deployed 2026-12-17)

Plan `docs/plans/2026-12-17-m3-p6-tiered-memory.md`. Implementer `codex/gpt-6-luna`. Base `cdb05e4`.
Implementation `43d8345` (`Add procedural precedence and relationship salience`); R1 fixes `9bdb729`
(deleted entity ID isolation: delete clears turn speaker + strips episode participants; reuse scrub; live-entity
joins/guards; stale-ID filters), `71196cf` (schema v6 turns owner_attribution_blocked default 0; gate/core
persist confident MISMATCH; consolidation honors block; owner attribution excludes applicable MISMATCH),
`709691d` (plan evidence); R2 fixes `3dca100` (scrub also sets owner_attribution_blocked=1 for delete/reuse),
`5ba00d8` (full `_run_turn` test applicable-vs-stale verdict memory attribution), `12e6579` (plan evidence).

Features: procedural/preference core facts from P1 (`remember that I always/never/prefer/don't like …`)
with precedence over generic semantic facts; procedural overflow sorts before generic priority facts;
unrelated overflow query-dependent. Relationship lifecycle: updates once per turn deterministic/idempotent
via schema v5 `relationships.last_turn_id` monotonic watermark (older unseen turn ids below watermark skipped
documented; no-turn_id max old last_seen; affinity 0..1 bounded documented formula); Owner attribution only
first-person turn when no applicable confident MISMATCH/known non-Owner speaker, or confident Owner match;
known speakers tracked separately; deletion/ID-reuse clears identity references and blocks Owner attribution
transfer; schema v6 migration idempotent/vec-less-safe; fail-soft. Affinity affects recall ranking only within
bounded 0.9–1.1 multiplier documented, per-entity scope/isolation, no override of core/reminders/tier safety;
tone modulation remains Phase 3. `ours` added to first-person markers documented.

Formal R1: qwen4-max APPROVED (2 P3: MISMATCH attribution; turn-speaker salience test); deepseek-1017
REJECTED (P2 deleted-entity ID reuse relationship/salience transfer + 5 P3 tests/comments/wording).
R2: qwen4 APPROVED (2 new P3: verdict_applicable wiring test; latency prose), deepseek REJECTED (new P3:
delete/reuse scrub missing owner_attribution_blocked=1). R3: both APPROVED (no new defects; Pi scratch
stale mutant note only — re-synced/corrected).

Verified merged main at `12e6579`: laptop 2400 passed / 7 skipped, Pi clean scratch 2404 passed / 3 skipped
(focused memory 598 both), mypy strict 33 files clean, ruff clean; 6/6 mutations killed R1 + kill checks R2/R3;
Pi benchmark final paired recall p99 36.363 idle / 38.570 loaded ms (gates ≤50/≤120), summary refresh
1.604 / 28.559 ms. Deployed 2026-12-17 (`12e6579`; backup pre-migration): migrations [1..6], relationships
columns last_turn_id, turns owner_attribution_blocked, 262 turns preserved, active facts core 1/semantic 5;
tars-core active/NRestarts=0, memory wired, state IDLE normal boot_generation 46-…, doctor 8/9 (PCA9685
expected until M6 P4). P5 (tier-aware API/UI + live verification) remains to close M3 P6.
