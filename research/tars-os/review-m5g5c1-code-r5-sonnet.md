# M5-G5 C1 code review R5 (Sonnet)

Code review, M5-G5 C1, round 5 (fixes only), `f3fc0a3..db105d6`: I found no P0-P3 problems.

**Round 4 findings**
- **Sol P2, "2-minute noodles" refused:** fixed. The sentence now stores "2-minute noodles" at ten minutes, in both word orders. "2 minute noodles", "30-minute to call Bob", "30-minutes", "30-to" and a bare "30-minute" are still refused. The new rows fail against the `f3fc0a3` parser.
- **Sol P2, non-ASCII digits sent to the model:** fixed. `reminder_attempt` now includes `_LEAD_IN_RE`, the parser's own time-first pattern. The other parser forms start with "remind me", which the detector already matched. The property test and outcome row R65 both fail without the fix.
- **Sonnet:** there were no P0-P2 findings. The three P3 points are also handled: punctuation before the count, a unit or "to" glued to the number, and the hyphenated task.

**New faults from the fixes**
- **Old against new parser:** I compared them on about 40 task texts, in both word orders.
  - "2-minute", "thirty-minute" and "sixty-second" tasks are now stored, as intended.
  - A task that opens with punctuation and then a bare count is now refused, for example `(2) call Bob` or a quoted `"9 to 5" watch`. This follows the written separator rule, speech output will rarely contain such punctuation, and the refusal is spoken and stores nothing.
- **Removing the word boundary after the count:** shorter matches such as "seven" inside "seventeen", or "2" inside "2nd", still leave ordinary tasks stored with their full text.
- **Long input:** nothing took more than 20 ms on 20,000-character runs.
- **Error texts and guide commands:** the diff changes none.

**What I ran**
- The reminders, outcomes and clock_line C1 test files all pass at `db105d6`.
- For the red check, I ran the new tests against the `f3fc0a3` source in temporary copies outside the checkout.
- I did not run the full suite, mypy, ruff or anything on the Pi.
- The checkout is unchanged.

SIGN-OFF: APPROVED — both round 4 P2 findings are fixed with tests that fail without the fix, and I found no new blocking fault.
