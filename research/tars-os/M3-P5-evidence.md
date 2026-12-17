# M3 P5 — memory recall + deterministic name extraction fix (CLOSED 2/2, deployed)

Owner report 2026-12-17: TARS "doesn't remember anything / keeps forgetting my name."
Live-DB diagnosis (read-only copy): 160 turns/19 episodes/6 active Owner facts incl. `facts:6
Owner name Stefan` (STT-garbled turn 71 "I am Stefan on, not boss."); recall never surfaced it
(FTS implicit AND missed short fact doc; vec ranked dialogue near-duplicates; alias hop absent);
local rules lacked name forms; assistant answered "you have not told me your name yet".

R0 commits (worktree, R1): `d3d91be` facts source + priority tier (`active_fact_docs`, relaxed
gate, first-person→Owner), `9e983a5` `parse_identity` name extraction, `13ca0d2` first-person
markers as gate stopwords, `4f2d1ae` plan doc. R1 reviews: qwen4-max APPROVED (P2 500-bound),
deepseek-1017 REJECTED (3 P2 + 4 P3). R1 fix commits `cd338ce` newest-first fact bound,
`35f1836` tier-0 boost only overlap-gated facts (tier-C ordinary RRF), `0d14aad` weak identity
forms create-only when no active name, stricter demonym/adverb gate, explicit `my name is`
supersedes only, `764632f` prefix coverage ≥0.8 + modal stopwords, `febee0e` first-person facts
source Owner-only + boost requires scope, `0cb103d` trailing conjunctions/lead-ins, `282cb85`
abstract-noun blocklist, `690ce7d` plan/red-count corrections. R2 both APPROVED; orchestrator
P3 fix `f8ac4c6` first-person source = Owner ∪ alias-resolved scoped entities + regression test.

Verified merged: laptop **2101 passed / 7 skipped**, Pi **2105 passed / 3 skipped**, mypy strict
33 files clean, ruff clean. Read-only live-DB copy probe (deployed code, real embedder): `facts:6
Owner name Stefan` first in block for "what is my name?", "Do you remember my name?", "who am I",
"what do you know about me?" with matching turns surviving. Latency p99 16.5 ms idle / 20.4 ms
loaded (gates ≤50/≤120). Deployed 2026-12-17 (`f8ac4c6`): tars-core active/NRestarts=0,
memory wired mike/pitch50 untouched, state IDLE normal boot_generation 42-…, doctor 8/9 (PCA9685
expected). Owner next says "my name is Stefano" to supersede STT-garbled `Stefan`.
Plan: `docs/plans/2026-12-17-m3-p5-memory-recall.md`.
