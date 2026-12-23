# M5-G2 implementation review R4 (Sonnet)

**M5-G2 implementation review, round 4, Reviewer 1, commit `d43f48e`**

I found no P0 or P1 problem. The four round 3 motion findings are fixed, and the emotion code matches plan §2 in everything I probed. One test gap is worth fixing.

## Findings

**[P2] No test fails if `filtered_stream` loses the `finish()` tail**
- **File:** `tests/test_emotion.py`, `test_filtered_stream_yields_the_filtered_chunks_and_the_finish_tail`; code at `src/tarsos/emotion.py`, `filtered_stream`.
- **Claim:** plan §2 requires the wrapper to yield `finish()` output at a clean end, and no test checks it.
- **Analysis:** the test's input ends in `[tone:ha`, which `finish()` drops, so the tail it checks is always empty.
- **Evidence:** in a scratch copy, replacing the tail yield with a bare `tone_filter.finish()` leaves every test in `test_emotion.py` passing. So does `tail = ""`.
- **Impact:** a later regression would silently cut the end of a reply such as `see item [1` from speech and history. The code is correct today.
- **Recommendation:** add a `filtered_stream` case ending in held ordinary text (`see item [1`, `hi [to`) and assert the exact pieces.
- **Confidence:** verified.

**[P3] "I cannot say" selects no shrug**
- **File:** `src/tarsos/emotion.py`, `_UNCERTAIN` and `_CONTRACTIONS`.
- **Evidence:** "I can't say." selects `talk_shrug`, but "I cannot say." selects nothing, because "cannot" stays one token and the list holds `can not say`.
- **Recommendation:** rewrite "cannot" to "can not" in `_tokenize`, with one test row.
- **Confidence:** verified.

**[P3] A non-ASCII name stops a farewell**
- **File:** `src/tarsos/emotion.py`, `_WORD_RE`.
- **Evidence:** "Goodbye Émile." and "Take care, Émile." select nothing, because the name is read as lowercase `mile`.
- **Recommendation:** match Unicode letters in the farewell tail.
- **Confidence:** verified.

**[P3] Two selection behaviours are untested**
- Swapping the greeting and uncertainty rules passes `test_emotion.py`.
- So does removing the punctuation break in negation, which is what lets "No, thank you." select `talk_happy`.
- **Confidence:** verified.

## Part 1: round 3 motion items

| Item | Result |
|---|---|
| 1, arm grammar | Fixed. My own oracle agreed with `_arm_accepts` on 8,638,277 move sequences (919 accepted), using positive and negative values. A prefix stop now needs an accepted full sequence, the same first arm moves and a stow-only recovery. The owner passes `declared` only for a stop. |
| 2, INA260 | Fixed. Check-only ticks no longer read it, and the stale-sample check on frames matches the schedule without those wakeups. Watchdog, throttle and lease checks remain. |
| 3, warning count | Fixed. The CLI's `NullHandler` hides only this warning, since `movement_store` has no other log call. |
| 4, farewells | Fixed for both reported cases and the sign-off cases that must still work. |

Against the `03a274d` source, the new tests fail for all four items. The INA260 test fails there for five of its six latency patterns (all but constant 0 ms).

## Part 2: emotion

- **Filter:** the numbered grammar, the 40-character boundary, the line-break rule, the rule 3 word, `finish` and the reminder echo behave as specified.
- **Mutations:** most were caught, including those on the window, line breaks, later labels, `well_formed`, source closing, negation, the greeting window and `DISABLED_TONES`.
- **Instruction:** it is 698 characters and lists all seven tags.
- **Removed classifier:** I found no trace of it in code, tests, scripts or models.
- **Ownership:** `core.py` and `llm.py` are unchanged by G2.

## Test runs
- `test_emotion.py`, the arm grammar, INA260, validator, parity, prefix recovery, velocity cap, CLI and movement store tests pass.
- `ruff`, `mypy` (56 files) and `git diff --check 9256875 HEAD` are clean.
- I did not run the full suite or anything on the Pi.

I changed nothing in the repo or in `wt-plan`. Probes and mutations ran on copies in my own scratch folder.

SIGN-OFF: APPROVED
