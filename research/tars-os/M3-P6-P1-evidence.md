# M3 P6 P1 — Tiered memory: Core-profile tier + extraction/injection (CLOSED 2/2, deployed 2026-12-17)

Plan: `docs/plans/2026-12-17-m3-p6-tiered-memory.md`. Implementer: `codex/gpt-6-luna` (owner crew).
Base `bb8c154`; final tip `947230c` (R3 fixes `23f61ca`, `1c420f5`, `947230c`); includes internal parser
cycle `f2739ed`..`efa41b0` (job title/state/role gates).

Features: `facts.tier` schema v2 + backfill (active core predicates `name/age/birthday/job/occupation` →
core; address/phone/email stay semantic); schema v3 reconciles legacy active job/occupation alias pair
(newest wins); always-on Core profile section first in `<memory>` (≤300 chars, deterministic, Owner-only,
never decayed/evicted in-section, reserved inside 1200 budget; overflow falls back to ordinary ranked
recall; dedup composition provenance); deterministic core extraction (explicit `my name is` supersede,
job change, explicit procedural/preference guardrails `remember that I always/never/prefer/don't like…`
as core multi-valued; weak forms create-only; consolidation parity); consolidation stale-turn guard now
single-valued only (additive guardrails preserved); prompt both protocols test.

R1 formal review: qwen4-max REJECTED (P2 consolidation stale guard drops additive guardrails + 3 P3);
deepseek-1017 APPROVED (3 P3). R1 fixes `c02f0b8`, `d88f397`, `1c05335`, `ddd5464`, `b38ed9d`.
R2 formal review: BOTH REJECTED on new P2 (v3 migration fired persisted vec-variant trigger before
reconcile → vec-created legacy-pair DB opened vec-less raised `no such module: vec0`). R2/R3 fix:
`_open_schema` swaps to `_TRIGGERS_BASE` transactionally before migrations, reconciles vec rows after,
installs capability triggers; rollback regression. R3 both APPROVED (reproduced red `no such module:
vec0` at b38ed9d → green 947230c; no new defects).

Verified merged main: laptop 2343 passed / 7 skipped, Pi 2347 passed / 3 skipped, mypy strict 33 files,
ruff clean. Deployed 2026-12-17 (`947230c`, backup pre-migration in `~/tars-spike/backups/`):
tars-core active/NRestarts=0, migrations [1,2,3], memory wired, state IDLE normal boot_generation 43-…,
doctor 8/9 (PCA9685 reset until M6 P4). Live-copy probe: Core profile always first (incl. unrelated
`play some jazz music`). **Live caveat:** owner's repeated "my name is Stefano" attempts were
STT-misheard and the active core name fact is currently `Tefamo` (earlier `Tefano`/`Naastefan`/`Stefano`);
needs owner correction/UI edit or spelling-confirm path in P5.
