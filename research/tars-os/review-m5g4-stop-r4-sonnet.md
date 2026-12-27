# M5-G4 Stop page code review R4 (Sonnet)

**Code review, M5-G4 Stop page, round 4 (`4655f37..fd71a18`)**

**Findings:** none at P0 to P3.

**(a) Round 3 findings are closed**
- **Clock rounding (Sol P2):** closed.
  - `advanceClock` (`src/tarsos/static/shell/stop.js:67`) now adds only the monotonic advance, so rounding no longer accumulates.
  - In a randomised run (date rounded to 1, 20 or 100 ms, monotonic clock to 0.005–100 ms, random offsets and tick gaps, 60 s each), the counted time stayed within ±100 ms of true time.
  - The two rounded-clock tests and the "date 50 ms ahead" test fail with the old `stop.js`.
- **White space sentence (Sol P2, Sonnet P3):** closed. `docs/deployment.md` now matches `HEADER_SAFE`. The doc test fails with the old text. The ordinary-space and tab behaviour tests pass both before and after, as expected, since behaviour did not change.
- **Round 3 decisions** (trimming the ends, click without `pointerId`): this diff does not touch them.

**(b) Ways to press and answers**
`live.js` is unchanged, and no reducer or event path changed. Only the clock step differs.

**(c) Lost presses and wrong or old answers**
I found no new way.

| Case | Time counted |
|---|---|
| Sleep of 1.2 s or 6 s, monotonic clock stopped | the full sleep |
| Date set back 10 s, 300 ms really passed | 300 ms |
| Date jumps forward 3 s | 3.3 s, which errs towards NOT CONFIRMED |
| Sleep of 0.9 s | 0, the accepted limit |

One limit follows from the rule: if a backward date correction of about the same size as a sleep lands in the same reading, the sleep is not counted. That needs a date that was already wrong by that much, so it is a constructed case, and the previous rule behaved the same way. I don't count it as a finding.

**Checks run**
- `tests/test_m5g4_stop_page.py`: all 88 pass at `fd71a18`.
- With `4655f37`'s `stop.js` and `deployment.md` in a scratch copy, 4 of the 7 new tests fail. The other 3 cover behaviour that did not change (sleep, ordinary space, tab).
- The one changed older test keeps the same expected values; only its comments changed.
- `git diff --check` is clean and the checkout is unchanged.

**Not checked:** real browsers, the other test files, mypy, ruff and the robot.

SIGN-OFF: APPROVED — both round 3 blockers are closed, and I found no broken press path, silently lost press or wrongly believed answer.
