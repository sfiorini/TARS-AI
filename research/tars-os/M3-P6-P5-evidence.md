# M3 P6 P5 — Tier-aware memory API/UI + core-profile editor + live verification (CLOSED 2/2, deployed 2026-12-17)

Plan `docs/plans/2026-12-17-m3-p6-tiered-memory.md`. Implementer `codex/gpt-6-luna`. Base `fff6e0f`.
Implementation `8fdfbf5` (tier-aware API + core-profile editor + tier-grouped `/memory` page), `188a68a`
(docs + live verification prep); R1 fixes `6517eb8`, `3991b0e`; orchestrator R2 P3 fix `001890e`
(copy checker multi-word Owner names + plan mutation count). No schema migration.

Features: `/api/memory` additive tier/provenance metadata (core/semantic/procedural, active/superseded,
fact_type, episode importance/valence, summary/relationship fields); bounded read endpoints
`/episodes`, `/summaries`, `/relationships` (relationship join directly, optional entity_id); core-profile
write `POST /api/memory/core-profile` adds/supersedes Owner core facts atomically (same-value semantic
fact promoted to core; procedural guardrail type; duplicate check inside txn; supersede history + index
deactivation + sync outbox with reuse-safe idempotency key; validation allowlist; 409 conflicts);
`PATCH /api/memory/facts/{id}` append-corrected value (owner-only core edit, non-Owner refused before no-op);
cases/owner/predicate casefold handling; sync-outbox reused-id collision controlled; auth model unchanged
(Bearer 401; GET/HEAD absent Origin allowed, wrong Origin/cross-site 403; mutations strict token+Origin;
unwired/503 after auth; int64 bounds). `/memory` UI tier groups Core profile (editable name/job/preferences/
guardrails with tier/provenance, core refresh on delete-fact), Semantic facts (newest-first 200 history
visible/disabled superseded), Episodes importance/valence, Working summaries read-only, Reminders existing,
Relationships read-only; XSS-safe; token only sessionStorage; DOM-stub executed tests. Checker
`scripts/m3p6_p5_recall_copy_check.py` read-only copy asserts exactly one active core name == expected,
old/other absent, recall lines for name question + unrelated query; multi-word names supported.
Docs: deployment API/page notes, limitations L24 summary per-turn only, L25 relationship salience-only
(no tone until Phase 3), L26 core-profile editing, L27 Owner-attribution rule; live verification checklist.

Formal R1: qwen4-max APPROVED (5 P3: delete-fact core refresh; mid-flight PATCH 409 + guardrail race;
missing Sec-Fetch-Site/int64/503 axes; page only syntax/needle tests; editable facts oldest-200 cap),
deepseek-1017 REJECTED (P2 core-profile semantic→core promotion + 7 P3). R2 both APPROVED (new P3 checker
multi-word names fixed 001890e). Verified merged: laptop 2443/7 skipped, Pi clean 2446/4 skipped (one run
hit known test_tts pacing flake, passed --lf), mypy strict 33 files, ruff clean; focused 743; 145 API/checker;
13/13 red→green; 7/7 mutations.

Deployed 2026-12-17 (`001890e`, pre-backup): tars-core active/NRestarts=0, state IDLE normal boot_generation
47-…, doctor 8/9 (only PCA9685 until M6 P4). Live verification: unauth GET /api/memory/entities 401; mutation
without/wrong Origin 403; authenticated endpoints 200 (entities 1, episodes 32, summaries 0, relationships 1);
POST core-profile `name=Stefano` created fact id13 tier=core active, superseded prior id12 `Tefamo`; read-only
copy checker passed exactly-one-active-name + both recall queries (`owner_name_fact_id 13`, source read-only,
temp copy); `/memory` page 200 (16,815 bytes) contains tier sections, no token/secret literal; doctor unchanged.
