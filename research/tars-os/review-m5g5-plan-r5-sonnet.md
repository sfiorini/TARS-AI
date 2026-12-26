# M5-G5 plan review R5 (Sonnet)

**Plan review, M5-G5 round 5 (fixes only), commit `f97b295`**

Both blocking findings from round 4 are resolved, and the change introduces no P0, P1 or P2 defect.

| Round 4 finding | Status |
|---|---|
| Sol P2: arguments that are not valid JSON | **Resolved.** In §1.1 they go out as `{}` in the copy, beside the error result. §1.6 adds the Chat and Responses capture, with call and result still paired. |
| Sol P2: no single admission point for the reminder write | **Resolved.** §1.3 checks the cached clock state first, then decides on one read of the live-turn snapshot, which is also the commit point. §1.6 adds the interleaving row, and it agrees with the existing replacement rows. |
| Sonnet P3: decode failure and re-encoding | **Resolved.** A string is re-encoded only when something was removed, and invalid strings have the fallback above. |
| Sonnet P3: "for tomorrow" scheduling phrase | **Not changed** (see the first finding below). |
| Sonnet P3: "in the evening" | **Resolved** in §1.5. |

**Findings (P3 only, none blocking)**

1. **[P3] §1.5 and the R4 line of the review log.** The log says the Sonnet P3 notes were "taken in", but the second one was not.
   - **Failure case:** at 08:00, "Remind me to call Bob for tomorrow at 9:00" is stored for today at 09:00.
   - **Fix:** add an outcome row that records this as accepted, or say in the log that the note was left.

2. **[P3] §1.6: the new "in the evening" rule has no outcome row.** Since the table drives the tests, add "Remind me at 8:00 in the evening to call Bob." → nothing stored, "I did not get the time …".

**Checked**
- Both round 4 reports and the diff `cd51b74..f97b295`.
- §1.1 to §1.6 of the plan, for consistency with the changed lines.
- In the code: tool argument validation and replay sites in `llm.py`, the published live-turn snapshot in `core.py`, and `create_reminder`'s transaction in `memory.py`.
- I ran no tests or network calls and changed nothing.

SIGN-OFF: APPROVED — both round 4 P2s are resolved and the small change introduces nothing that blocks building C1.
