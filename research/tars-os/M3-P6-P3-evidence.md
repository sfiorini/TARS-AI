# M3 P6 P3 — Episodes, working summary, and prospective reminders

**Implementation status: code and verification complete; not deployed.** Product repo:
`~/Projects/TARS-OS`, branch `main`, base `95b005c`, initial P3 tip `f9b3eb8`, R1 follow-up tip
`5fd7d74`; working tree clean.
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
- `31b2bfc` — deduplicate covered turns, bound summary rendering, narrow reminder requests, render
  reminder due times locally, and pin the reminder `top_k` cap.
- `019a9cf` — validate caller-supplied summary timestamps against retention and row-cap eviction
  before writing.
- `a1914b7` — record the R1 follow-up behavior, verification and Pi measurements.
- `3bfac91` — reject past summary timestamps that would be evicted by the 32-session limit.
- `a6ce5d0` — record the final retention-cap test and final gate/latency measurements.
- `d850a1c` — require explicit upcoming-reminder wording rather than a bare “upcoming” mention.
- `4737c5c` — document the narrower reminder intent phrases.
- `5fd7d74` — record the final Pi retry, latency measurements and reminder-intent red/green case.

## Behavior and migration

Consolidated episodes receive deterministic `importance` in `[0,1]` and `valence` in `[-1,1]`;
legacy NULL values remain neutral. Schema v4 adds `session_summaries`, indexes for time-ordered and
ID-ordered session-turn scans, and transactional/idempotent migration from v3. Summaries are local,
extractive, capped at 600 characters and 32 sessions, hidden after 30 days, and pruned on the next
summary write. Each refresh scans at most 200 next-unwatermarked turn IDs; it stops at the first turn
still present in prompt history, so timestamp reversal cannot advance coverage past an unsummarized
turn.

At the initial P3 tip, recall selected relevant pending Owner reminders, reminders due in the next
24 hours, or all pending Owner reminders after an explicit reminder query. The R1 follow-up below
records the narrowed intent trigger and the `top_k`/tier-budget output cap. Recall does not claim or
change reminder delivery state; L2 delivery semantics are unchanged. Tier order is Core → facts →
reminders → episodes → current-session summary → working turns. Relationship updates and tone
modulation remain outside this package.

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

## Pi latency at initial P3 tip `f9b3eb8`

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

## R1 follow-up (latest tip `5fd7d74`)

- Recall excludes same-session indexed turns at or below a rendered summary's `covered_turn_id`,
  preventing duplicate excerpts while leaving later turns eligible. A summary that exceeds its
  remaining working allowance is truncated after intact provenance with an ellipsis. If even its
  provenance prefix cannot fit, it does not consume a working `top_k` slot.
- Generic “remember”, “due”, and bare “upcoming” mentions no longer request every pending reminder.
  Explicit reminder requests still select pending Owner reminders, including overdue rows, but output remains bounded by
  `top_k` and the prospective-tier budget plus carry. Displayed due times use the robot's local
  timezone abbreviation. Reminder delivery state remains read-only to recall. Tests pin unrelated
  “upcoming concert” and “due to rain” negatives, plus “what is upcoming?” as an explicit ask.
- `upsert_session_summary` accepts timestamps within retention when the row remains among the
  newest 32 sessions, and rejects older or over-cap timestamps with a pre-write `ValueError`. The
  v4 migration code is unchanged; the regression suites and a disposable vec-less v3→v4
  migration/reopen probe passed. Refresh runs before each user-turn recall only; no idle or
  `CloseSession` hooks are implemented.
- The seven-node R1 follow-up selection failed **6 / passed 1** against `f9b3eb8` source in a
  temporary checkout; the `top_k` cap control was already passing. At `5fd7d74`, all seven passed.
  The focused five-file memory selection passed **574**. Full laptop: **2,376 passed / 7 skipped**;
  Pi scratch: **2,380 passed / 3 skipped**. Strict mypy passed on 33 source files and ruff passed
  on both platforms.

| Updated Pi measurement | p50 | p99 | max | Samples |
|---|---:|---:|---:|---:|
| Recall idle | 35.771 ms | 36.866 ms | 37.164 ms | 120 |
| Recall during consolidation | 34.791 ms | 45.413 ms | 63.649 ms | 120; all overlapped |
| Summary refresh idle | 1.033 ms | 1.467 ms | 1.952 ms | 120 |
| Summary refresh during consolidation | 1.126 ms | 26.540 ms | 30.344 ms | 120; all overlapped |

The run used the same disposable P3-context DB shape and real Arctic embedder. Its consolidation
loop processed all 40 turns, created two episodes, applied two proposals, embedded 67 rows, and
reported no worker errors or drops. Both recall p99 values remain within their ≤50 ms idle /
≤120 ms loaded gates. The final Pi suite's first run and isolated TTS retry reproduced the known
TTS pacing test race; the second full suite passed. No deployed tree, live DB, or hardware was
touched.
