# Plan review A10 R4 (Sonnet)

I found no P0, P1 or P2 problems. All five round 3 findings are resolved.

| Round 3 finding | Status | Check |
|---|---|---|
| (1) `curious` comparison (P2) | Resolved | I recomputed the figures from the folder 2 and 4 ledgers. On the 109 shared prompts, judged-agreed tags give `i3` 5/10, `i4` 1/9 and `i7` 3/7, as stated. None of the probed texts in the scripts names interest in the listener or an oddity, so the open limitation is stated truthfully. |
| (2) Thanks word rule | Resolved | `emotion.py` matches only "thanks" and "thank you". It runs after farewell, greeting and uncertainty, and it does not change the tag score. |
| (3) Resampling uses one batch | Resolved | It is now disclosed, and the percentages agree with `odds.txt`. One wording point is below. |
| (4) More than three places shorter | Resolved | The text now says "among others in three places that matter here". |
| (5) Author description not traceable | Resolved | The quote matches `attempt2/author-task.md` and attempt 1's top-up task. Attempt 1's main task did not contain it. |

The text `i7` itself is not touched by this diff.

**Findings**

`[P3] "Archived curious batch" can be read as attempt 2's batch — §7 A10, Limits, resampling sentence — the sentence before it uses "the curious batch, which has 40" for attempt 2's batch. odds.py actually resamples the replies to attempt 1's 30 curious top-up prompts (the 40 case only draws more from those 30) — say "with the replies to attempt 1's 30 curious top-up prompts as the only top-up".`

SIGN-OFF: APPROVED — the five round 3 findings are resolved, the new numbers and statements I checked hold, and only one non-blocking wording point remains.
