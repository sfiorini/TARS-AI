# Plan review A10 R2 (Sonnet)

The numbers are recomputed and the checks are done; here is the verdict.

**Findings**

**[P2] The `curious` yield figure is wrong** — `docs/plans/2026-12-22-m5-gaps.md`, A10 "Limits"
- **Problem:** the plan says "12 agreed replies of 30 aimed prompts". The `i7` set had all 260 main prompts plus 30 `curious` top-up prompts. The main set already holds 36 prompts aimed at `curious`, so 66 were aimed.
- **Where the 12 came from:** all 12 came from the top-up prompts. The main set gave **0** agreed `curious` replies, also under `i0` and `i6`.
- **Why it matters:** this is the weakest emotion in the last attempt, and the text makes it look much better than it is. With 36 main prompts aimed at `curious`, attempt 2 will very likely depend on the top-up batch.
- **Suggested fix:** "`curious` stays the weakest: the 36 main prompts aimed at it gave no agreed reply; all 12 came from the 30 top-up prompts."

**[P3] Wrong count of texts** — A10 "Probes" and "Limits"
- **Problem:** "seven texts (`i0` the present one)" is wrong. There are eight: `i0` plus `i1` to `i7`. The archive README repeats "Seven".
- **Suggested fix:** "seven new texts besides the present one (`i0`)". "Best of seven" is then correct.

**[P3] The new text is still not fully aligned with the definitions** — §2 text and the §7 sentence "`i7` follows the definitions"
- **`curious`:** it is now only "asking for more of a story". The definition also covers interest in the listener or an oddity.
- **`happy`:** "Gladness or praise" drops thanks, which `i0` and the definition both name.
- **`concerned`:** it wins only "even with a joke". The definition says it wins over everything.
- **Suggested fix:** do not change the probed text for this. Say in §7 that these three points are shortened.

**Round 1 findings**

| Finding | Result |
|---|---|
| 1. Text contradicts the definitions | Resolved in substance; the rest is the P3 above |
| 2. `happy` too narrow | Widened; "thanks" is in the P3 above |
| 3. Voice matching not recorded | Resolved |
| 4. 44 neutral prompts | Resolved: 54 (216 + 54 = 270), and attempt 1's shortfall is recorded |
| 5. Scopes differ | Resolved: §3 now matches `score_tone`, and the script is unchanged |
| 6. Top-up could be tailored | Resolved: frozen batches, run whole, chosen by the existing rule |
| 7. Precedence tests would test nothing | Resolved: the plan moves them to an enabled label |

**Numbers**
- **Confirmed from the raw files:**
  - every figure in the `i0`/`i6`/`i7` table
  - 85 % resample figure, as printed in `final.txt` (not re-run)
  - 9/97, and 11/99 with the top-up
  - 6 of 1,089 fallback replies
  - 44 neutral aims in attempt 1
  - the plan text is exactly the probed `i7`, 699 characters
- **Not checked:** the attempt 2 hashes and contents, because I did not open that set.

SIGN-OFF: REJECTED — one P2: the plan's `curious` yield figure has the wrong denominator and hides that the main prompts produced no agreed `curious` reply.
