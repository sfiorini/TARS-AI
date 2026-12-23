# Plan review A10 R1 (Sonnet)

**Review of `63ab0e1` (plan amendment A10), round 1**

**Findings**

**[P2] The new text contradicts the label definitions on mixed replies** (`docs/plans/2026-12-22-m5-gaps.md`, §2 "Text (A10)" and §7 "Limits")

- **Jokes:** the text says "amused for **any** joke, teasing or irony". `docs/emotion-labels.md` says a plain answer with one light joke at the end is `neutral` if the answer is the point.
- **Concern:** "Concerned wins a mix" is gone, so a safety warning with a tease now falls under "any joke" and would be tagged `amused`. The definitions say `concerned` wins over everything. In G3 that reply would get `talk_happy`.
- **Why the probe doesn't cover this:** concerned recall of 6 of 6 is a small sample. A10 doesn't say whether any of those six contained a joke.
- **Suggested fix:** say amused applies when the joke carries the reply, and that concerned wins even over a joke. Trim elsewhere to stay within 700 characters, then repeat the probe. If you keep the measured text instead, A10 should name both departures from the definitions and accept them.

**[P2] Wellbeing checks now point to `curious`** (same text)

- The old text put "a wellbeing check" under `concerned`. The new text drops it and redefines curious as "curious if you ask to know more".
- "Are you all right?" asks to know more, but the definitions label it `concerned`.
- The same wording also captures clarifying questions and plain task questions, which the definitions label `neutral`.
- A10 records that the wellbeing check was dropped, but gives no evidence about such replies.
- **Suggested fix:** restore "or asking if they are okay" under concerned, and narrow curious to real interest in hearing more about the person or their story. Repeat the probe together with the fix above.

**[P3] `happy` is narrower than its definition** (same text)

"Sincere praise or thanks" drops the calm gladness, relief and warmth that the definitions include. A glad reply with no praise could come out `neutral`. In the probe, i1's happy recall was 13 of 15. Restore "gladness" if the trimming leaves room.

**[P3] One probe condition is not recorded** (§7 "Probe")

`probe_tone.py` ran with `voice_matching=False`, while attempt 1 ran with it on. I expect little effect on tone, but "Limits" should say so.

**What checks out**

1. **Figures:** I recomputed every cell of the probe table from the raw labels, and all match. So do the attempt 1 figures: macro precision 0.765, the per-tone precisions, agreement, neutral false positives, and the one agreed `excited` reply. The delay and character figures match their score files. The plan's text is 699 characters and identical to the probe's `i1`.
2. **Text:** apart from the findings above, it is clear and within the limit.
3. **Fairness of attempt 2:** I found no hidden easing. The script's scoring does not read `DISABLED_TONES`, so disabling `excited` changes no score. The aimed counts to repeat are 44 neutral and 36 per tone.
4. **Consistency:** the §2 and §3 edits agree with the rest of the plan, including the two-failed-rounds rule for the body check.
5. **Scope:** in a scratch copy with the new text and `excited` disabled, I ran the emotion, live-script, talk parity and expressive catalog tests. The one failure was `test_label_rows_select_on_the_first_clause_only[excited-talk_excited]`, which the scope's last line covers. I did not run the rest of the suite.

The repository was left unchanged.

SIGN-OFF: REJECTED — the chosen instruction contradicts the label definitions on jokes, concern precedence and wellbeing checks, and A10 neither fixes nor fully records this.
