# M3 P6 — Tiered memory milestone (CLOSED 2/2, deployed 2026-12-17)

Plan `docs/plans/2026-12-17-m3-p6-tiered-memory.md`, D24 memory follow-up (M3 P5 recall fix + M3 P6).
Milestone packages:
- **P1** `947230c` core-profile tier: schema v2/v3 core backfill + legacy job/occupation reconcile, always-on
  Core profile ≤300 chars Owner-only never-decayed in-section, deterministic name/job/preference/guardrail
  extraction, consolidation additive-guardrail fix, vec-less migration trigger fix (`M3-P6-P1-evidence.md`).
- **P2** `144c132` tiered recall assembly: deterministic per-tier budgets/redistribution Core→facts→episodes→
  working (+prospective slot), session/history dedup, cross-tier provenance merge, provenance-safe truncation,
  Pi idle/loaded latency gates (`M3-P6-P2-evidence.md`).
- **P3** `6904a4c` episodic salience + working rolling summaries + prospective reminders: schema v4
  session_summaries/indices, deterministic episode salience clamp/NaN-neutral, 600-char/32-session/30-day
  per-turn extractive summaries with contiguous coverage/compaction dedup/truncation, pending Owner reminder
  tier exact-intent/local-time/top_k+budget, L2 untouched (`M3-P6-P3-evidence.md`).
- **P4** `12e6579` procedural precedence + affective/relationship: procedural core facts precedence over generic
  semantic; relationship updates once per turn monotonic watermark live-entity only, delete/reuse scrub blocks
  Owner attribution, schema v5 last_turn_id + v6 owner_attribution_blocked/turns persistence, bounded 0.9–1.1
  salience per-person isolation, tone remains Phase 3 (`M3-P6-P4-evidence.md`).
- **P5** `001890e` tier-aware API/UI + core-profile editor + live verification: additive tier/provenance metadata,
  core-profile POST/PATCH editing with atomic promotion/supersede, bounded episode/summary/relationship reads,
  tier-grouped `/memory` UI, read-only copy checker, limitations L24–L27, docs (`M3-P6-P5-evidence.md`).

All packages formal 2/2 (qwen4-max + deepseek-v4.1-flash-1017) after fix rounds; deployed live after each
with pre-backups; final schema migrations [1..6]; live Owner name corrected via authenticated API Tefamo→Stefano
(fact id13 active core; id12 superseded) and copy checker passed. Final gates laptop 2443/7, Pi 2446/4 skipped,
mypy strict 33 files, ruff clean; doctor 8/9 (PCA9685 until M6 P4).
Remaining accepted limitations tracked in docs/limitations.md L24–L27 (per-turn-only summary refresh, relationship
salience-only/no tone, core-profile editing/UI scope, Owner-attribution rule).
