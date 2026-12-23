# Plan review A10 R3 (Sonnet)

**Findings**

[P2] The `curious` comparison does not support keeping the text — `docs/plans/2026-12-22-m5-gaps.md`, A10, the `curious` bullet (about line 842 at `1982e2bf`)
- **Problem:** The counts are as the probes record them, but they come from different prompt sets. `i3` (7/15) and `i4` (4/15) come from probe 2 (118 prompts, 18 of them top-up). `i7` (12/19) comes from the 290-prompt set (30 top-up).
- **Same prompts:** On the 109 prompts that `i3`, `i4` and `i7` all saw, agreed `curious` hits over tags are:

  | Text | Hits / tags |
  |---|---|
  | `i3` | 5/10 |
  | `i7` | 3/7 |
  | `i4` | 1/9 |

  So "the wider wordings were worse" holds for `i4` but not for `i3`. The samples are small, and `i3` also differs from `i7` in other clauses.
- **Untested parts:** Neither `i3` nor `i4` names interest in the listener or an oddity, so leaving those out was never compared with including them.
- **What does not separate them:** "`i7` tagged all 12 agreed `curious` replies" is true, but `i1`, `i3`, `i4`, `i5` and `i6` also tagged every agreed `curious` reply in their probes.
- **Suggested fix (text only, no new probe):** Keep `i7`, and replace the comparison with what is shown. For example: "Wordings for the listener or an oddity were not probed. 'Real interest' variants showed no clear gain (on shared prompts `i3` 5/10, `i4` 1/9, `i7` 3/7). On the same 290 prompts, `i0`'s 'real interest' was 9/19 against 12/19 for `i7`. A change needs a new probe."

[P3] "Shorter than they are in three places" is not complete — same section, the line before the bullets
- **Problem:** The text also shortens other definitions. `sad` drops loss, disappointment and loneliness. `excited` drops amazement, anticipation and a big win. `amused` drops reacting to something funny. `neutral` drops offers, confirmations, times and lists.
- **Suggested fix:** Write "among others, in three places that matter here".

[P3] "The clearer description the top-up author had" cannot be traced — Limits
- **Problem:** It does not say which author or which description is meant, and I found no author brief in the evidence I was allowed to read. I did not open the attempt 2 set.
- **Suggested fix:** Quote the description, or point to the archived brief.

**Round 2 findings**

| Finding | Status |
|---|---|
| (1) `curious` yield | Resolved. There are no agreed `curious` replies among the 36 main prompts aimed at it, and all 12 come from the 30 top-up prompts. The batch size of 40 matches §3. |
| (2) Concern wins over everything | The answer holds: all 22 agreed `concerned` replies were tagged `concerned`, nearly all of them warnings or safety advice. |
| (2) `curious` narrower than the definition | Recorded, but the reason given needs the P2 fix. |
| (3) `happy` without thanks and warmth | Soundly answered. Recall is 16 of 20, and the thanks word rule exists. |
| (4) Gate for proven emotions | Resolved. 85 %, 55 %, 89 %, 47 % and 76 % match `odds.txt`. |
| (5) Eight texts | Resolved. |

Keeping the probed `i7` text is sound. Only the recorded `curious` justification needs correcting.

SIGN-OFF: REJECTED — one P2: the `curious` comparison given for keeping the text mixes different prompt sets and does not hold for `i3` on shared prompts; a text-only correction resolves it.
