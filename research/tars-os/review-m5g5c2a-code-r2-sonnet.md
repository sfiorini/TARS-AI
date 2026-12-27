# M5-G5 C2a code review R2 (Sonnet)

Round 2 review of 069a6ba: I found no blocking problem.

**Findings (all P3, not blocking)**

- `[P3]` `src/tarsos/stt.py:54-56`: the comment on `SIGNAL_FREE_PEAK` still says the limit is "reasoned, not measured; confirm it on the robot". The brief says it has now been measured (quietest half second of the owner's room peaks at 109/32768, limit 8). Fix: record that measurement in the comment.
- `[P3]` `src/tarsos/settings_dialog.py:45,291-292`: "Set your humor before a thousand percent", with no question open, asks "Did you mean humor 40 percent?". "thousand" stays a word, so the tail passes the no-number check. This is a constructed sentence, and nothing is stored without a yes. Fix, if wanted: reject "thousand" and "million" in the tail.
- `[P3]` `src/tarsos/persona.py:443` and `settings_dialog.py:526`: "Set your humor to - 5 percent" or "to minus, five percent" returns not-mine and goes to the model. Plan 1A.3 says a set form with a sign gets the correction. Nothing is stored, and I don't expect the recogniser to write it this way. Fix: run the exact grammar on the same sign-joined text.

**What I checked**

- **Round 1 points:** every point in both reports is closed in code.
  - **Numbers:** signs and decimals, including minus zero and ".50".
  - **Ordinary talk:** every listed sentence now stays quiet, the four required questions still ask, and the exclusions hold after openings and leads.
  - **Answers:** the yes forms work, and the rejected ones stay rejected.
  - **Smaller points:** "setting" or "level" after the name, the Parakeet silence guard, the docstring order, the stronger outcome table and the boot comment. The "humor setting percent" test is back.
  - **STATE.md:** the rsync exclude lists now include the Parakeet directory.
- **Tests fail without the fixes:** I ran the head tests against the 6d6bc53 sources (`core.py` kept at head). The new cases fail in the outcome, settings dialog, persona and Parakeet files.
- **Tests at head:** `test_m5g5c2a_outcomes`, `test_m5g5c2a_reducer`, `test_settings_dialog`, `test_persona` and `test_stt_parakeet` pass. One real-model test is skipped by default. It passes when pointed at the v3 model copy in the review scratchpad.
- **Broken commands or answers:** the recorded sentences I probed and the table rows behave as before or as the plan says.
- **Unconfirmed numbers:** I found no realistic way to store one. My probes of signs, decimals, out-of-range words and hyphenated "minus" gave no value.
- **Merge with part 2c:** the only conflict was two helpers added side by side in `core.py`, and both are kept. `git diff --check c32a160 069a6ba` is clean.

I did not run the full suite, mypy or ruff. The checkout is unchanged.

SIGN-OFF: APPROVED — all round 1 points are closed with tests that fail without the fixes, and only three non-blocking P3 items remain.
