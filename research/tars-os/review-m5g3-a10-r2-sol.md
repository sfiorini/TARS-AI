# Plan review A10 R2 (Sol)

[P2] Mixed replies still have conflicting rules — [§2, line 123](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:123) — `i7` makes every answer or piece of advice neutral, while concern only explicitly takes precedence over a joke. Advice that warns of real danger therefore fits both instructions. The label guide gives `concerned` priority over every other tone. Limit the neutral rule to plain answers and advice, and make concern’s precedence explicit.

[P2] `curious` now excludes genuine interest outside a story — [§2, line 123](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:123) — Asking more about the listener or an oddity can qualify under the label guide. `i7` only names asking for more of a story. Restore genuine interest as the criterion and distinguish it from routine clarification. The recomputed table matches the raw labels, and all 12 agreed `curious` replies for `i7` came from the 30 top-up prompts.

[P3] `happy` still omits warmth and sincere thanks — [§2, line 123](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:123) — “Gladness or praise” leaves out replies whose tone is warm or grateful without expressing either. Restore those cases within the character limit.

[P3] The bootstrap percentage overstates what the probe establishes — [§7, line 842](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:842) — The two named gates pass in 3,389 of 4,000 resamples. In 1,587 of those, `curious` is unproven. Only 1,731 of 4,000 also meet the proven-emotions gate. Report 85% as the resample frequency for the two metrics and state how often the same resamples also meet the proven-emotions gate.

[P3] The probe count omits one wording — [§7, line 823](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:823) — The raw files contain `i0` through `i7`. Say “seven candidates plus the baseline.”

SIGN-OFF: REJECTED — The proposed instruction still conflicts with the label definitions on concern precedence and genuine curiosity.
