# M5-G5 C2b code review R5 (Sonnet)

**Findings, C2b code review round 5 (`7e91329` to `1fab3df`)**

No P0, P1 or P2.

**[P3] A spaced hyphen does not count as the dash after a bare lead time** ([memory_rules.py:1016](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/src/tarsos/memory_rules.py:1016))
- **Reason:** `_BARE_LEAD_END` accepts a comma, an en dash or an em dash, but not `-`. Plan 1B.3 treats a spaced hyphen as a dash ("a hyphen needs the space"), and the head forms do too.
- **Failure case:** "Remind me around 8 PM - call Bob in 10 minutes." was refused on `7e91329`. On `1fab3df` it is stored for 3:10 PM with the task "around 8 PM - call Bob". "around 8 PM - to call Bob" behaves the same.
- **Why only P3:** the sentence gives two conflicting times, so nobody is likely to say it, and the reply reads the stored time back.
- **Fix:** add `|\s+-` to the lookahead, and add a test row with a spaced hyphen.

**[P3] The new plan sentences separate the examples from their rule** (`docs/plans/2026-12-25-m5-g5-conversation.md:345`)
- **Reason:** the lead-word text was inserted before the parenthesis of examples.
- **Failure case:** "remind me tomorrow at 8 AM to call Bob in ten minutes" and the 9 PM example now read as examples of unknown lead words, not of two times.
- **Fix:** move the parenthesis back to directly after the day-word list.

**(a) Round 4 findings: closed**
- **Sonnet's P2:** the "in about", "in around" and "in exactly" sentences, including the time-first form, now get the fixed reply. The about/of path does too.
- **The "about 8 PM news" and "one o'clock mass" P3s:** both are stored again.
- **The other P3s:** other lead words are settled by decision, and the plan now states the lead-word rule.

**(b) Regressions**
I compared 3,256 generated sentences on both commits, covering set, attempt, question, cancel, read and answer.
- **Newly stored:** all have a bare lead word before a clock time, with a later "in 10 minutes".
  - Most follow the written rule that without "to", a comma, a dash or the end, the words are task text. This includes "around 8 PM call Bob …" and "about 8 PM tonight to …".
  - The spaced hyphen is the exception above.
- **Newly refused:** only sentences whose start is a lead-word time or delay.
- **Other changes:** some "about/of … in about …" sentences no longer count as model questions, and "in about ninety minutes, remind me …" is now an attempt. Both are intended.
- **Cancel, read and answer:** no changes.

**(c) Cancel and stored time**
I found no new way to cancel without a yes, and no reply that names a different time from the one stored. In `src`, only `memory_rules.py` changed.

**What I ran:** the eleven `tests/test_m5g5c2b_*.py` files, one at a time, with no failures. I did not run the full suite, mypy, ruff or `git diff --check`. The checkout stayed clean.

SIGN-OFF: APPROVED — the round 4 findings are closed, and the two remaining points are non-blocking P3s.
