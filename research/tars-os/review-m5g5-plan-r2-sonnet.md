# M5-G5 plan review R2 (Sonnet)

**Round 2 findings (commit 0b4dfd5)**

**Round 1 status**
- These are resolved: insertion point per wire format, unsynchronised clock, reminder success path, budget and `_PRECEDENCE` wording, anchored attempts, no end-stripping for reminders, DST, echo paths, deployment scope and outcomes, C2 authorisation, and C3 recall.
- One part of Sonnet's P1 is only partly resolved (remember requests, finding 2).

**Findings**

1. **[P2] §1.3: the question-shape exclusion drops reminders that work today** (new in the rewrite).
   - **Reason:** "Remind me … about/of …" is declared "not an attempt and goes to the model".
   - **Failure:** `parse_remind` today stores "Remind me about the oven in 10 minutes" and "Remind me of the meeting at 14:00" (I confirmed both with a local probe). Under §1.3 they go to the model, which the abilities text tells to say nothing was set. If the builder leaves `extract_explicit` on that path, the reminder is stored anyway while TARS denies it, and the owner sets a duplicate.
   - **Fix:** parse first. A sentence with a valid time is a reminder whatever its second word. Apply the question-word exclusion only when parsing fails. Add both sentences as outcome rows.

2. **[P2] §1.2: remember requests can be claimed when nothing was stored.**
   - **Reason:** the abilities text advertises "remember facts". Its "it was not understood" rule covers only settings and reminders. The §1.4 openings do not apply to remember parsing, and a successful store gives the model no note.
   - **Failure:** `parse_remember("Can you remember that my bike code is 4512?")` returns None (confirmed). The model has been told it can remember facts, so it can answer "Sure, I'll remember that" with no fact stored.
   - **Fix:** add one sentence, such as "You are not told whether a fact was saved, so never say you saved one". Alternatively, give a per-turn result note, or drop "remember facts". Add an outcome row.

3. **[P2] §1.3: "tomorrow at …" is false for reminders more than one day away.**
   - **Reason:** the rule is "tomorrow at … if it is not today", while delays run up to 30 days (`memory_rules.py:105`).
   - **Failure:** "Remind me in 48 hours to water the plants" is confirmed as "tomorrow at 8:05 PM".
   - **Fix:** say "tomorrow" only when the local date is today plus one, otherwise the weekday or date. Add a row.

4. **[P2] §1.5: compound durations store the wrong time once "a" and "an" are accepted.**
   - **Reason:** the delay forms stop at the first unit and take the rest as the reminder text.
   - **Failure:** "Remind me in an hour and a half to call Bob" is stored at one hour with the text "and a half to call Bob". The same shape with digits already does this today. The owner cannot cancel it by voice.
   - **Fix:** if the captured text starts with "and …" after a delay, treat it as not parsed. Add a row.

5. **[P3] §1.3: name the single write path.** `_memory_before_turn` calls `extract_explicit`, which also creates reminders and adds the old "unparseable" note (`core.py:1510`). "Recorded in history and memory as today" could double-store. Say the reminder branch and that note leave that path, and assert exactly one row.

6. **[P3] §1.1, echo:** "the exact generated line" is made inside the LLM stream and can differ between tool rounds. Say how the core reply filter gets it, or match the fixed `[Current local date and time: …]` shape. Remove it before the tone filter, so a tag after an echo still counts as leading.

7. **[P3] §1.5, small gaps:**
   - "A day word beside a wall time" could mean adjacent only. The first "not parsed" row has "tomorrow" far from the time, so say "anywhere in the sentence".
   - Add a trailing "… at 8 p.m." row, because the punctuation strip leaves "8 p.m".

8. **[P3] §1.7:** add "What time is it?" to the owner test. "What day is it" will not show a wrong time zone on the Pi.

**Scope:** to get C1 onto the robot sooner, the AM/PM wall-time forms in §1.5 and their rows can move to C2. Finding 3 still applies to long delays. The openings, number words, date line and fixed replies should stay.

**Checked**
- I read the plan, the diff from 3940209 and both round 1 reports.
- In the code I checked the three providers' request builders, the tool loop and refusal retry, the turn path in `core.py`, the reminder and remember parsers, the persona grammar, the tone filter and the clock check.
- The stop and movement matchers still receive the original transcript.
- The abilities text is about 730 characters, within the 1,000 limit.
- I ran only a small local parser probe, not the test suites. I did not check wire rules against vendor documentation.
- I changed nothing in the checkout.

SIGN-OFF: REJECTED — the rewrite drops working "remind me about/of" reminders, and the remember claim, the "tomorrow" confirmation and compound delays can still tell the owner something false or store the wrong time (P2).
