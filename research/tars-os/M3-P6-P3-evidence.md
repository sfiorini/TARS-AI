# M3 P6 P3 — Episodes, working summary, and prospective reminders

**Implementation status: code and verification complete; not deployed.** Product repo:
`~/Projects/TARS-OS`, branch `main`, base `95b005c`, tip `f9b3eb8`; working tree clean.
No live database was opened or changed, and no robot deployment or hardware I/O occurred.

## Commits

- `2093f69` — schema v4 session-summary storage and episode salience.
- `8fe9356` — summary refresh and pending-reminder recall tiers.
- `0483ecc` — initial P3 plan and benchmark evidence.
- `51eb461` — contiguous summary ID watermark and separate timing metric.
- `f334068` — reminder eligibility and prefix-match regression tests/fix.
- `135bc3b` — exact episode salience tests.
- `89c162b` — summary-refresh latency instrumentation and docs.
- `f9b3eb8` — review-follow-up evidence and gates.

## Behavior and migration

Consolidated episodes receive deterministic `importance` in `[0,1]` and `valence` in `[-1,1]`;
legacy NULL values remain neutral. Schema v4 adds `session_summaries`, indexes for time-ordered and
ID-ordered session-turn scans, and transactional/idempotent migration from v3. Summaries are local,
extractive, capped at 600 characters and 32 sessions, hidden after 30 days, and pruned on the next
summary write. Each refresh scans at most 200 next-unwatermarked turn IDs; it stops at the first turn
still present in prompt history, so timestamp reversal cannot advance coverage past an unsummarized
turn.

Recall reads pending Owner reminders only. It includes relevant reminders (bounded prefix matching),
reminders due in the next 24 hours, or all pending Owner reminders after an explicit reminder query.
Neutral queries exclude unrelated overdue reminders. Recall does not claim or change reminder
delivery state; L2 delivery semantics are unchanged. Tier order is Core → facts → reminders →
episodes → current-session summary → working turns. Relationship updates and tone modulation remain
outside this package.

## Red/green and tests

The initial seven-node P3 test selection failed on the pre-implementation source due to missing v4
schema/APIs, NULL episode metadata, empty reminder stage, and absent summary refresh. During review
fix work, the plural reminder-match and backwards-clock watermark regression tests failed against the
pre-fix implementation and passed after the fixes. The nine-node fixes selection passed at tip.

Laptop focused selection: `test_memory_rules.py`, `test_consolidation.py`, `test_memory.py`,
`test_recall.py`, `test_memory_core.py` — **567 passed**. Full laptop suite: **2369 passed / 7
skipped**. Full Pi scratch suite: **2373 passed / 3 skipped**. Strict mypy: 33 source files clean;
ruff clean on both platforms.

The qwen fixes-only R2 report recorded a throwaway-copy mutation battery of **8/8 killed** (reminder
request branch, salience weights, summary timing/wiring, ID-order/break behavior, migration index,
and plural token matching). This is reviewer-reported mutation evidence; no product files were
mutated for those checks.

## Pi latency

Measured on Pi scratch with the real Arctic embedder, temporary SQLite data, 120 samples per
condition, and full consolidation running concurrently. Recall workload: 2,001 facts, 150 episodes,
600 indexed turns, 128 seed vectors, 20 pending Owner reminders, and a working summary.

| Measurement | p50 | p99 | max | Samples |
|---|---:|---:|---:|---:|
| Recall idle | 34.072 ms | 35.111 ms | 35.135 ms | 120 |
| Recall during consolidation | 34.318 ms | 37.890 ms | 38.363 ms | 120; all overlapped |
| Summary refresh idle | 1.003 ms | 1.490 ms | 1.783 ms | 120 |
| Summary refresh during consolidation | 1.134 ms | 25.238 ms | 28.394 ms | 120; all overlapped |

Summary timing uses a separate 280-turn fixture and rolling history windows; those rows have no
`memory_index` entries and are session-isolated from recall. Both recall p99 values meet the ≤50 ms
idle / ≤120 ms loaded gates. The consolidation loop processed all 40 pending turns and embedded 202
rows with no worker errors or drops. One of two proposer streams reached its 8 s timeout and was
aborted fail-soft; consolidation completed successfully. Reproduction command and full measurements
are in `docs/plans/2026-12-17-m3-p6-tiered-memory.md` in TARS-OS.
