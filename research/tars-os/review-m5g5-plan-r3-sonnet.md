# M5-G5 plan review R3 (Sonnet)

**Round 3 findings (commit dd380ef)**

All round 2 findings from both reviewers are resolved, except that the new day-word rule, written for Sol's boundary finding, leaves one wrong-time case (P2 below).

- **Sol:** resolved are header replay across tool rounds and midnight, the fact-save result, the write fence, the commit rule and the three carried-over gate checks. The wall-time boundary is now defined for both forms.
- **Sonnet:** resolved are "about/of" reminders, remember claims, "tomorrow" beyond one day, compound delays, the single write path, echo matching by shape, the "8 p.m." row and "What time is it?".

**Findings**

1. **[P2] §1.5, lines 86-87: a trailing day word in the time-first form is stored for the wrong day.**
   - **Reason:** time-first is refused only when the day word directly follows the time, and later words count as task text. The R2 text promised a day word was "never silently today", and that no longer holds.
   - **Failure:** at 10:00, "Remind me at 9 PM to water the plants tomorrow" is stored for today at 21:00. The reply is "I will remind you at 9:00 PM: water the plants tomorrow", which sounds correct. The reminder fires a day early, and the owner cannot cancel it by voice.
   - **Same class:** the time-last form accepts a day word in the middle, as in "Remind me to call Bob tomorrow morning about the car at 9:00".
   - **Fix:** in both wall-time forms, refuse a day word at the end of the task text unless "for", "about" or "of" precedes it. This keeps "to buy tickets for Friday". For time-last, also refuse a bare "tomorrow" or "tonight" anywhere in the task text. Add a "nothing stored" row for each of the two sentences.

2. **[P3] §1.1, line 41: signed reasoning blocks.** "Every non-system part" would include replayed Anthropic thinking blocks and any opaque reasoning items. Editing one can break its signature and fail the tool round. I found no request that turns thinking on, so say these blocks are replayed unedited or dropped whole.

3. **[P3] §1.2, lines 57-58: "No note means nothing was saved" is not literally true.** Identity and job-change sentences ("My name is Bob", "I now work as a welder") save a fact without a note. A duplicate core fact also returns no result. The prompt wording stays safe because TARS just does not claim the save. Either give these a note or narrow the sentence to remember requests.

4. **[P3] §1.3: keep speaker attribution on the new branch.** The reminder turn now skips `_memory_before_turn`. The branch should still persist it with the same owner attribution and mismatch veto (`core.py:1487-1496`).

**Checked**
- I read the revised plan, the removed lines in the diff from 0b4dfd5 and both round 2 reports.
- In the code I checked the reminder, remember and identity parsers, `extract_explicit`, the pre-model memory phase, the persona and fixed-reply path, `create_reminder`, `clock_synced`, the web tool loop and the replay builders for all three providers.
- A local parser probe confirmed that today's parser does not match compound time-last delays, so they stay unparsed. It also confirmed the three identity and job forms parse outside the remember grammar.
- The stop and movement matchers still get the original transcript.
- I ran no test suites and no vendor documentation check. I changed nothing in the checkout.

SIGN-OFF: REJECTED — the new day-word boundary can store a wall-time reminder a day early when "tomorrow" follows the task, with a confirmation that sounds right (one P2).
