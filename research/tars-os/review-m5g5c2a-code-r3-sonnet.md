# M5-G5 C2a code review R3 (Sonnet)

Code review, M5-G5 C2a, round 3 (069a6ba..43e3f46): no P0, P1 or P2 findings.

**Findings (all P3, not blocking; none needs to hold the merge)**

- **[P3] [persona.py:465](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/persona.py:465): an en or em dash between a letter and a number is read differently for words and digits.**
  - With "What number should humor be?" open, "No—fifty" sets 50, while "No—50 percent" is refused.
  - With no question open, "Set your humor to—fifty percent" asks about 50.
  - Plan 1A.3 says a sign is the same in front of digits and words. It also says the dash is a sign "only when it touches the number", so it can be read either way here.
  - I rate it P3 because reading 50 is very likely what the speaker meant, and I don't expect the recogniser to write a dash touching a spelled-out number.
  - Fix: either say in the plan that a dash after a letter is punctuation before a word, or drop the letter lookbehind for en and em dashes.
- **[P3] [persona.py:463](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/persona.py:463): some constructed forms still give the unsigned value.**
  - The forms are U+2010, U+2011, U+2012, U+2015 or U+2796 before the number, and "-, 50", "-. 50" or "-(50)".
  - With "What number should humor be?" open, each sets 50. These dash characters are not in the plan's sign list.
  - Fix, if wanted: add the dash characters to the sign class.

**What I checked**

- **(a) Round 2 points are all closed:**
  - "Okay, humor" and "Okay, 4" count as a yes.
  - The Unicode minus and "No, - fifty" are refused.
  - A negation inside a "before" tail gives nothing.
  - The outcome test now compares one combined call order.
  - The `SIGNAL_FREE_PEAK` comment states the robot measurement.
  - "hundred", "thousand", "million" and "billion" in a tail count as numbers.
  - "- 5" and "minus, five" get the correction.
- **Tests without the fix:** with the head tests on the 069a6ba sources, rows N15–N20, Y10, Y11 and the new dialog and persona cases fail. The comment change has no test, and the trace change is itself a test.
- **Tests at head:** the outcomes, settings dialog, persona, C2a reducer and Parakeet files pass, with one Parakeet test skipped.
- **(b) Clear commands and answers:**
  - "seventy-five", "a hundred", "twenty-one percent" and the recorded heard-as sentences I probed still work, and the outcome table passes.
  - "seventy - five" with spaces is now refused, which follows the written sign rule.
  - The new rule that drops "before" followed by a question word is slightly stricter than the plan. It broke none of the listed forms.
- **(c) Signs, decimals and range:** my probes of signed, decimal and above-100 forms found nothing stored or proposed beyond the two items above and the allowed spaced dash.
- **Hygiene:** `git diff --check` is clean and the checkout is unchanged.

I did not run the full suite, mypy or ruff, and nothing was tested on the robot.

SIGN-OFF: APPROVED — every round 2 point is closed with tests that fail without the fix, no blocking regression was found, and only two P3 items remain.
