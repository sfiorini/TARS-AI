# M5-G5 C1 code review R3 (Sonnet)

I found no P0-P2 problems. All five blocking points from the two round 2 reports are fixed, and each has a test that fails on 3f604c0. I found three minor P3 items.

**Round 2 points**

1. **Comma after a bare number** ("1 hour 30, to call Bob"): now not parsed. "2 eggs", "2 eggs are boiling" and "a second coat" are still stored as tasks.
2. **Time-first compound delays:** all six sentences on the fix list are now reminder attempts and get the fixed reply. "In 10 minutes the bus leaves, remind me why we go" still goes to the model, and the settled cases are unchanged.
3. **Time of day before a final wall time:** "ask who works at night" is kept whole with AM or PM, and the sentence is not parsed without it. A time-of-day phrase after the time is still removed.
4. **JSON-escaped brackets in error texts:** removed in every bracket form the tests try. An error text without the line is left unchanged.
5. **Clock step 4:** it now reads the running service by invocation ID. The remaining `journalctl --user` uses are outside the C1 section. I took your Pi check of the command as given.

**Findings**

[P3] `src/tarsos/memory_rules.py:863`: a dash or a Unicode ellipsis after the bare count is not treated as punctuation.
- **Failure:** "Remind me in 1 hour 30 — to call Bob" is stored one hour ahead with the text "30 — to call Bob". "…" behaves the same way. The plan says "punctuation".
- **Why not blocking:** I expect speech-to-text to produce these rarely, but I did not check the robot's engine.
- **Fix:** add `…`, `—`, `–` and `-` followed by a space to the lookahead. Keep "2-minute noodles" as a task.

[P3] `src/tarsos/clock_line.py:38`: the line survives in an error text when the body escapes "/" as `\/`.
- **Failure:** `[Current local date and time: …, America\/Chicago (UTC-06:00).]` passes through `_error_text` unchanged, because the line pattern allows no backslash in the body.
- **Why not blocking:** this fix list only covered brackets, and I know of no configured provider that escapes this way.
- **Fix:** allow `\\/` in the body of the error-text pattern.

[P3] `tests/test_m5g5c1_clock_line.py:607`: the new HTTP capture test checks attributes named `detail` and `code`, which don't exist on the error.
- **Effect:** `error_code` is never checked. The `detail` text is still covered through `str(error)`, and `error_code` goes through `_error_text` in the constructor.
- **Fix:** use `error_code`, and put the escaped line in the body's `type` and `code` so the check means something.

**What I checked**

- **Diff and contract:** I read the source and docs diff against sections 0 and 1 of the plan on `main`.
- **Tests:** the reminders, outcomes and clock_line C1 files pass at 022d7e8, run one at a time.
- **Red before green:** with the 3f604c0 source, the new tests fail. In the outcomes file, the failures are R47 and R58 to R62.
- **Slow matching:** the time-first check is linear. The new escape pattern grows quadratically on long runs of backslashes, but took about 0.03 s at 8,000 characters, and the HTTP error body is capped at 8,192 bytes.
- **Not run:** I did not rerun the full suite, mypy or ruff. The checkout is unchanged.

SIGN-OFF: APPROVED — all five round 2 blocking points are fixed with tests that fail without the fix; only three P3 items remain.
