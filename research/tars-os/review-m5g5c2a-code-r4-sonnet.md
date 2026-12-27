# M5-G5 C2a code review R4 (Sonnet)

**Code review, M5-G5 C2a, round 4 (43e3f46..23dfcd6): no P0, P1 or P2 findings.**

**Findings**

- **[P3] [persona.py:456](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/persona.py:456): part of the second round 3 Sonnet P3 is still open.**
  - **State:** "What number should humor be?" is open.
  - **Sentences:** "-, 50", "-. 50", "-(50)" and `-"50"`.
  - **Result:** each sets humor to 50, so the minus is dropped. The dash characters from that finding are now handled.
  - **Severity:** these are constructed forms that I don't expect the recogniser to write, and the contract's sign rule only speaks of spaces.
  - **Fix, if wanted:** let the minus class skip punctuation before the number, or leave it and record it as accepted.
- **[P3] [plan line 210](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/docs/plans/2026-12-25-m5-g5-conversation.md:210): U+2796 is missing from the plan's sign list.** The code now treats it as a minus. Fix: add it beside U+2212 and U+FF0D.

**What I checked**

- **(a) Round 3 points:**
  - Sol's P2 is closed by the new dash decision: "No—fifty" and "No—50 percent" both fill 50. "Set your humor to—fifty percent" and "to—50 percent" both ask about 50.
  - Sonnet's first P3 is closed the same way.
  - Sonnet's second P3 is closed for the dash characters and U+2796, but not for the punctuation forms above.
- **Tests without the fix:** I ran the head tests on the 43e3f46 sources.
  - These fail: outcome rows R01 and R08, two persona cases (U+2015 and U+2796), and seven settings dialog cases (the new sign characters, "No—50 percent" and the set form).
  - R02–R07 and R09 already passed, because they pin behaviour that did not need to change.
- **(b) Clear commands and answers:** the outcome table passes, including the owner's recorded rows. "seventy-five" (also with each Unicode dash), "a hundred", "no, fifty" and "Fifty." still fill the right value.
- **(c) Signs, decimals and range:**
  - I probed U+2010 to U+2015 with signed, decimal and above-100 values, with and without a letter before the dash.
  - A dash touching a number with no letter before it was refused. A spaced dash, or one directly after a letter, was read as punctuation, as the plan allows.
  - No decimal or above-100 value was stored or proposed.
- **Tests at head:** the outcomes, persona and settings dialog files pass.
- **Hygiene:** `git diff --check` is clean and the checkout is unchanged.

I did not run the full suite, mypy or ruff, and nothing was tested on the robot.

SIGN-OFF: APPROVED — the round 3 blocking finding is closed under the written dash rule with tests that fail without the fix, no regression was found, and only two P3 items remain.
