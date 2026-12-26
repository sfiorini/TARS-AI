# M5-G5 C1 code review R5 (Sol)

[P2] The hyphenated-unit exception lets a compound delay through. “Remind me in 1 hour 30-minute 15 seconds to call Bob” now stores a reminder for one hour later with “30-minute 15 seconds to call Bob” as the task. I reproduced the write through core and confirmed that `f3fc0a3` refused it. Reject duration continuations after a hyphenated unit and keep “2-minute noodles” as a positive control. [memory_rules.py:855](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/memory_rules.py:855)

[P2] The detector now backtracks quadratically on whitespace after a delay. `In 10 minutes` followed by 8,000, 16,000, or 32,000 spaces and `the bus leaves.` took 0.19 s, 0.77 s, and 3.10 s respectively. The baseline took under 1 ms in each case. Give the comma and no-comma forms separate whitespace branches, such as `(?:\s*,\s+|\s+)`, and add this input to the linear-time test. [memory_rules.py:929](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/memory_rules.py:929)

Both round-four blockers are fixed. The hyphenated-task regression tests, the Unicode-digit detector test, and core outcome R65 failed against `f3fc0a3` as expected. All three focused C1 test files passed at `db105d6`, and the checkout stayed clean. The round-five diff contains no clock error or deployment guide changes.

SIGN-OFF: REJECTED — a compound delay can store a reminder too early, and the detector introduces quadratic matching.
