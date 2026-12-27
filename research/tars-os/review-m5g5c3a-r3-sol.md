# M5-G5 C3a code review R3 (Sol)

[P2] [memory_rules.py:892](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/memory_rules.py:892) Removing abbreviations entirely changes which word counts as the start of a value. `I live in N.Y., US.` stored `N.Y., US` on `9725bdf` and produces no fact on `7739977`. Removing `N.Y.` makes the refusal check treat `US` as an opening pronoun. Keep abbreviations as tokens that cannot match either refusal list, so they retain their position.

[P2] [memory_turns.py:30](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/memory_turns.py:30) A Unicode line separator still lets the asks test join words across lines. With TARS’s `You have eight cars` stored in an episode, `How are you` followed by U+2028 and `Said another way, how many cars do I have?` exposes the reply. Split with `str.splitlines()` before checking sentence punctuation.

[P3] [recall.py:1049](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/recall.py:1049) The batch read meets the one-query requirement but materializes full turn rows for episodes that never reach rendering. With 30 matching risotto episodes, both commits rendered the same block length. Two laptop runs in opposite order showed these p50 / p99 ranges in milliseconds. The Pi latency gate remains unverified. Keep the single query and read only the fields needed to render an entry.

| Turns per episode | `9725bdf` p50 / p99 | `7739977` p50 / p99 |
|---:|---:|---:|
| 10 | 0.48–0.57 / 0.51–1.44 | 0.70–0.84 / 0.74–1.17 |
| 30 | 0.79–0.86 / 0.89–1.11 | 1.71–1.96 / 1.82–2.75 |
| 100 | 2.00–2.14 / 2.22–2.95 | 5.74–6.10 / 6.84–8.53 |

Five focused test files passed. I verified old-summary rejection and rebuild, summary caps, recall budgets and attribution, the one-query count, and the scoped `test_recall.py` edits. The forced SQLite rollback now leaves both turns pending, and retry saves both facts. In the two- and three-turn name matrix, mixed explicit, remembered, and weak forms matched normal processing. Both commits still diverge for an empty name slot when the first of two weak names fails to write.

SIGN-OFF: REJECTED — abbreviation handling drops valid location facts, and Unicode line breaks can still expose TARS’s words on an ordinary question.
