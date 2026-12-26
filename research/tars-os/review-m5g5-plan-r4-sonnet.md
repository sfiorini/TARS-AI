# M5-G5 plan review R4 (Sonnet)

**Plan review, M5-G5 round 4, commit `cd51b74`**

All round 3 findings from both reviewers are resolved, and I found no blocking defect in the rewrite.

| R3 finding | Status |
|---|---|
| Sol: escaped header in replayed arguments | Resolved in §1.1: decode, clean, re-encode, plus the capture case in §1.6. |
| Sol: fact-save status with a missing store or a failure after commit | Resolved in §1.2, with four cases in the outcome row. |
| Sol: replacement between guard and commit | Resolved in §1.3: the guard is the commit point, and the outcome row agrees. |
| Sol: "next Friday" | Resolved in §1.5, with a rejection row. |
| Sonnet P2: trailing day word stored for the wrong day | Resolved: a day word anywhere in a wall-time sentence is rejected, and both failing sentences have rows. "Buy tickets for Friday" is still stored whole. |
| Sonnet P3: signed reasoning blocks | Resolved in §1.1. |
| Sonnet P3: "no note means nothing was saved" | Resolved: narrowed to remember requests. |
| Sonnet P3: speaker attribution | Resolved in §1.3. |

**Findings (all P3, none blocking)**

1. **[P3] §1.1, lines 41-42: arguments that are not valid JSON.** The rule assumes the replayed argument string decodes. A builder could raise on a malformed tool call, or pass it through unscrubbed. Say that a decode failure falls back to the literal scrub, and that a string is re-encoded only when something was removed, so its bytes otherwise stay as the model sent them.

2. **[P3] §1.5, lines 89-90: the "for/about/of" exception also covers a scheduling phrase.** At 08:00, "Remind me to call Bob for tomorrow at 9:00" is stored for today at 09:00, with "call Bob for tomorrow" as the text. The reply names no day. This is unlikely phrasing and can be left, or given an outcome row that records the choice.

3. **[P3] Not introduced by this rewrite, noted for the builder: §1.5, "in the evening".** "Remind me at 8:00 in the evening to call Bob" matches the old time-first form and is stored for 08:00. Treating "in the morning/afternoon/evening" and "at night" after a wall time as not parsed would close it.

**Checked**
- Both round 3 reports, the diff `dd380ef..cd51b74` and the full plan.
- In the code: `create_reminder` and the store transaction, the old reminder patterns, and the Chat and Responses tool replay in `llm.py`.
- I ran no tests or network calls and changed nothing.

SIGN-OFF: APPROVED — every round 3 finding is resolved and the rewrite introduces nothing that blocks building C1.
