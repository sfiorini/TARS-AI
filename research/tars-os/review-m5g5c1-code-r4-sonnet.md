# M5-G5 C1 code review R4 (Sonnet)

I found no P0-P2 problems at f3fc0a3, only three P3 items.

**Round 3 findings**
All are resolved:

| Finding | Status | Evidence |
|---|---|---|
| Dash or ellipsis after the second count (Sol P2, Sonnet P3) | Fixed | The new rows fail on 022d7e8 and pass now. |
| No-break space in the time-first form (Sol P2) | Fixed | The property test fails on 022d7e8. That sentence is now an attempt. |
| "In training, seconds remind me…" taken as an attempt (Sol P2) | Fixed | The test fails on 022d7e8. The comma-separated "1 hour, 30 minutes" and "five hundred" forms are still attempts. |
| Quadratic scan on backslash runs (Sol P2) | Fixed | The timing test fails on 022d7e8. I timed up to 128,000 characters, including runs of `\/` and repeated prefixes: all linear, 5 ms at most. |
| Escaped slash in the zone name (Sonnet P3) | Fixed | The new row fails on 022d7e8. |
| HTTP capture test attribute names (both P3) | Fixed | It now asserts on `error_type` and `error_code`. This is a test-only change. |

**Findings**

[P3] `src/tarsos/memory_rules.py:852`: the new `\b` after the count lets a unit glued to the number through.
- **Failure:** "Remind me in 1 hour 30minutes to call Bob" is stored one hour ahead with the text "30minutes to call Bob". 022d7e8 refused it. "30hours" and "30to" behave the same way.
- **Why not blocking:** speech-to-text would have to join the number and the word, which I think is very unlikely. The parser never accepted glued forms as a delay, and the spoken confirmation repeats the odd text.
- **Fix:** also refuse when the count is directly followed by a unit or "to", for example `(?:COUNT)(?:(?=(?:seconds?|minutes?|hours?|to)\b)|\b(?!…))`. Add a test row. "3D print check" stays a task.

[P3] `src/tarsos/memory_rules.py:852`: an ellipsis or full stop *before* the count is not a separator.
- **Failure:** "Remind me in 1 hour … 30 to call Bob" (also with "...") is stored one hour ahead with the text "… 30 to call Bob".
- **Why not blocking:** 022d7e8 did the same, and the fix list names only spaces, commas and dashes.
- **Fix:** add `.` and `…` to the leading separator class. "30 mins" and "30min" are also stored this way, as before; they could go in with C2.

[P3] `src/tarsos/memory_rules.py:843`: "2-minute noodles" and "2-hour parking ends" after a delay are now refused.
- **Effect:** 022d7e8 stored them as tasks, and the fix list's own example says "2-minute noodles" is a task. The code follows the written rule instead, and a test comment reports the conflict.
- **Why not blocking:** the refusal is spoken and nothing is stored, so it is on the safe side.
- **Fix:** none needed. If the example should win, allow a unit that is hyphen-joined to the count and followed by another word.

**What I checked**
- **Diff and contract:** I read the whole `022d7e8..f3fc0a3` diff, the parser and detector code, and the plan's §1 on `main`.
- **Tests:** the reminders, clock_line and outcomes C1 files pass at f3fc0a3. I ran the new reminder and clock_line tests against the 022d7e8 source in a temporary copy.
- **Probes:** I ran edge sentences through the parser and detector, old and new. No sentence in the grammar of §1.5 stopped working.
- **Docs and error texts:** this change touches no guide command. An error text holding the line with `\\/` (doubly escaped slash) is still left as it is, which I consider too contrived to report as a finding.
- **Not run:** the full suite, mypy and ruff. The checkout is unchanged.

SIGN-OFF: APPROVED — every P0-P2 finding from both round 3 reports is fixed with a test that fails without the fix; only three P3 edge cases remain.
