# M3 P6 P2 — Tiered recall assembly (CLOSED 2/2, deployed 2026-12-17)

Plan: `docs/plans/2026-12-17-m3-p6-tiered-memory.md`. Implementer `codex/gpt-6-luna`. Base `e64b5ee`;
implementation `eb21dbb`, `5c80121`, `9452750`; R1 P3 fixes `e0cfe3c`, `144c132`.

Features: deterministic tiered assembly inside total budget 1200 chars — T0 Core profile ≤300 always first
(P1 preserved), T1 Semantic facts (P5 overlap-gated boost/first-person Owner∪alias scope preserved),
T2 Episodic (episode importance ranking where present), T3 Working/recent turns with current-session
filtering + prompt-history dedup, T4 Prospective slot reserved for P3; forward redistribution of unused tier
budgets; hard cap incl. header/provenance/ellipsis/CJK; deterministic block order Core→facts→episodes→working;
provenance grammar `[ref_table:id]` + separator preserved at truncation boundary; cross-tier duplicate ref
merged with combined sources in canonical order; `hits` exact block order/provenance; episode importance
clamp/NaN neutrality; core call wiring passes history/session exclusion; P5/P1 semantics intact; FTS-only and
empty-store paths unchanged. New `scripts/measure_p2_recall_consolidation.py`.

R1 formal: qwen4-max APPROVED (2 P3), deepseek-1017 APPROVED (4 P3). Merged P3s: core provenance separator
boundary (prefix intact/text-only truncation + boundary tests); latency evidence attribution (P5 live-copy
16.5 ms vs P2 2001-fact/150-ep/600-turn/128-vec 33.9 ms; controlled same-store laptop A/B ~1.05×: FTS-only
6.81→7.16, FTS+vec 7.65→7.91) + real Pi full `run_consolidation` load probe (idle p99 33.918 ≤50, loaded
p99 59.567 ≤120, 120/120 overlapping samples); tier-carry tests now genuinely fund core→facts/facts→episodes/
reminders→episodes; overflow-core wording reworded + first-person overflow regression. R2 both APPROVED (no
new defects).

Verified merged: laptop 2356 passed / 7 skipped, Pi 2360 passed / 3 skipped, mypy strict 33 files, ruff clean.
Deployed 2026-12-17 (`144c132`): tars-core active/NRestarts=0, memory wired, state IDLE normal boot_generation
44-…, doctor 8/9 (PCA9685 expected). Live-copy probe shows tiered block (Core profile → episodes → turns)
and hits order; active core name still `Tefamo` (STT) for owner correction/UI edit.
