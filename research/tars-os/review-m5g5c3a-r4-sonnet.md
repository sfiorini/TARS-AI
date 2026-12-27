# M5-G5 C3a code review R4 (Sonnet)

Round 4 review of `7739977..7244c05`: I found no P0, P1 or P2. All four round-3 behaviour points are closed, and the fixes break nothing that blocks. One P3 concerns the benchmark claim.

**Findings**

`[P3]` [memory.py:2113](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/memory.py:2113): the light rows recover only part of the slowdown, and the report's benchmark result does not reproduce.
- **Case:** 30 candidate episodes with risotto in each summary, question "risotto dinner plan". This is the implementer's own benchmark script with its output folder moved, run on exported source trees.
- **Result:** p50 in ms on this laptop:

| Turns per episode | `9725bdf` | `7739977` | `7244c05` |
|---:|---:|---:|---:|
| 10 | 0.51 | not run | 0.64–0.69 |
| 30 | 0.83–0.85 | 1.77–1.79 | 1.36–1.48 |
| 100 | 2.06–2.10 | not run | 4.45–4.47 |

- **Against the goal:** at 30 turns the new commit is 0.50–0.64 ms above `9725bdf`, so the goal of at most 0.5 ms is slightly missed.
- **The report's table:** it shows the new commit at or below `9725bdf`. It also says the JSON `tree` field came out empty, so its before and after runs may have measured the same code. That cause is my inference.
- **Reach:** even several times slower on the Pi, this is a few ms against the plan's 50 ms p99 limit (plan line 474). The Pi itself is unmeasured.
- **Fix:** none needed to merge. Correct the report's claim. If the time matters later, read text only for the episodes that are actually rendered.

**What I checked**
- **Abbreviations:**
  - "N.Y., US", "N.Y. US" and "L.A. there" are stored again.
  - "U.S.", "I.T." and "U.S. Virgin Islands" are still accepted.
  - "tea,but,coffee", "A.I., not", "U.K. and France", "it." and "US" are still refused.
  - Against `7739977`, only those three restored values differ in my set.
- **Asks test:**
  - Ordinary questions give the same result as on `7739977`.
  - The one change is that "Did you… say anything about cars?" is now False. "..." already did that, and it follows the work-order decision.
  - U+2028 and the other line breaks are covered by the split and by the new tests.
- **Light source rows:** the join, filter and order are unchanged. The five fields used for labels, blocked turns, speakers and entry order are all filled. `recall` is the only caller.
- **TARS's words:** the labelling and gating code is unchanged. The asks test only got stricter, and I found no new way to show TARS's words unlabelled or unasked.
- **Existing tests:** the diff only adds tests to `tests/test_m5g5c3a_outcomes.py`. `tests/test_recall.py` is untouched.
- **Test runs:** both C3a test files, `test_recall.py`, `test_consolidation.py` and `test_memory_api.py` passed. The checkout stayed clean.

**Not run:** the full suite, mypy, ruff, the switch-off mutations and any Pi gate.

SIGN-OFF: APPROVED — the round-3 points are closed with no blocking regression; one P3 on recall timing and the report's benchmark claim.
