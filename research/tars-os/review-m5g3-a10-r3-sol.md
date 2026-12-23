# Plan review A10 R3 (Sol)

[P2] The `curious` comparison does not support the wording claim — [A10, §7](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:842) — The reported counts are correct, but `i3` and `i4` were scored on a different prompt mix and changed several parts of the instruction. On prompts where both `i3` and `i7` had agreed labels, `i3` scored 4/9 and `i7` scored 3/7. `i7` caught all 12 of its agreed `curious` replies, all from the top-up. That leaves coverage of interest in the listener or an oddity unresolved — Keep the probed `i7` on the strength of its overall results and record the narrower `curious` coverage as an open limitation.

[P3] The thanks rule only covers explicit cues — [A10, §7](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:844) — The 16/20 recall is correct. The word rule matches `thanks` and `thank you`, subject to gesture precedence, and does not cover warmth or implicit gratitude. It also has no effect on the tag score — Qualify the mitigation and record the remaining gap.

[P3] The resampling uses only the `curious` top-up — [A10, §7](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:849) — The percentages match the archived output. The simulation draws from one batch, while §3 runs every eligible batch and pools their replies when scoring eligible emotions. In particular, `excited` also fell below 12 in the probe — State that the figures are conditional on resampling only the archived `curious` batch.

SIGN-OFF: REJECTED — The `curious` comparison does not establish that the broader wording performed worse.
