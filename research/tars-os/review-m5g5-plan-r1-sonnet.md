# M5-G5 plan review R1 (Sonnet)

**M5-G5 plan review, round 1 (full, cold)**

**Findings**

**[P1] §1.2: the abilities text tells the model that successful requests failed.**
- **Reason:** it covers settings, reminders, web search and remembering, then says "if such a request reaches you, it was not understood and nothing was changed or stored". Only persona commands stop before the model (`core.py:3727`).
- **Failure cases:**
  - Every search request reaches the model by design, so "What's in the news today?" may get "that didn't come through".
  - A reminder that was just stored reaches the model too, and clashes with the §1.4 note.
  - "Remember that my job is X" is stored (`core.py:1510`) and reaches the model with no note.
  - The memory store can be `None` (`core.py:1279`) and web can be off, yet the text still advertises both.
  - "Cancel my reminder" is answered as a misheard set-reminder.
- **Fix:**
  - Limit "did not take effect" to settings changes, and to reminders or remember requests that have no success note this turn.
  - Add a success note for stored facts.
  - Say that search requests are for the model to carry out.
  - Build the list from what is enabled, and name what voice cannot do yet (list or cancel reminders, forget).
  - Add an outcome row for each of these.

**[P2] §1.1 and §1.2: the new system text does not fit the prompt and contradicts it.**
- **Reason:** the longest prompt is already exactly 1,850 characters, pinned by `tests/test_persona.py:168-174`. C1 adds the abilities text and the date-line sentence with no budget or placement. `_PRECEDENCE` (`persona.py:253`) says "You cannot change these settings yourself", while the new text says never say you cannot.
- **Failure case:** the suite goes red, or the builder silently cuts fixed or safety text. The model gets both instructions and keeps saying "I can't change my settings".
- **Fix:** give the new limit, or a separate system block. Give the exact wording of both additions and the rewritten precedence sentence.

**[P2] §1.3: trailing removal can cut words out of a reminder, and relaxed openings create new reminder "attempts".**
- **Failure cases:**
  - "Remind me in 5 minutes to call Tars" stores "to call". The same happens with "…to check the printer is okay" and "…to make a plate for me".
  - "Can you remind me what my name is?" becomes `remind me what…`. It matches `_ATTEMPT_RE` (`memory_rules.py:804`), so the model is told a reminder was not set and asks for a time.
- **Fix:**
  - For reminders, never strip trailing words from the captured text. Strip only after a complete time expression, or only politeness set off by a comma.
  - Exclude question shapes ("remind me what/who/how/of…") from attempts.
  - Add all of these as outcome rows.

**[P2] §1.4: "A reminder attempt anywhere after the removed opening" is ambiguous and, read literally, wrong.**
- **Failure case:** searching anywhere flags "Can you tell me a joke about reminders?", which §1.5 lists as a false positive.
- **Fix:** "the text, after removing the opening, begins with an attempt form".

**[P2] §1.4: the time rules are not complete enough to build from.**
- **12-hour forms:**
  - `8 p.m.` is a likely transcription, and the punctuation strip leaves `8 p.m`. It has no row.
  - "Tomorrow at 9" without AM or PM is undefined, since "next time the clock shows it" does not apply.
  - `at 12`, 12 AM and 12 PM are undefined.
  - It is unstated whether `at 8:30` or `at 09:00` is now 12-hour or 24-hour. Today they are 24-hour, with tests at `test_memory_rules.py:174-211`.
- **Day words inside the text:** "Remind me tomorrow to call Bob at 9" fits the "to X at TIME" shape. With bare hours it is stored for today, with "tomorrow to call Bob" as the text.
- **DST:**
  - A time in the spring-forward gap silently shifts by an hour.
  - In the repeated autumn hour, `_local_wall_epoch` takes the first occurrence. A time that will come round again in 40 minutes goes to tomorrow, against the "next time" rule.
- **Fix:** add a table of input, now, and due time or "not set" for each case above, including "at 8 tonight" and "at 8 pm tomorrow". Any unconsumed day word means "not set".

**[P2] §1.1 and §1.4: there is no reminder rule for an unsynchronised clock.**
- **Failure case:** the Pi boots without NTP and its clock is hours behind. "At 8 PM" is computed and confirmed from the wrong time. "In 2 minutes" stores a time already past in real terms, so it fires as soon as NTP syncs. The unconfirmed mark only goes to the model.
- **Fix:** decide per form. For example, refuse wall-clock forms with a fixed note. Either refuse delay forms too, or say in the confirmation that the clock is unconfirmed. Add both rows.

**[P3] §1.1: consolidation gets the line but not the sentence explaining it.** Its system prompt is separate (`consolidate.py:889-898`), so the proposer could store the date as a fact, or resolve "tomorrow" in old turns against now. Add one sentence to that prompt and a test.

**[P3] §1.1: "ours is always first" is false.** Memory and recall system blocks and older history turns come before the newest user message and can contain an imitation. Say instead that the genuine line is the one at the start of the newest user message.

**[P3] §1.1: name the insertion point and the clock details.**
- Each provider has two body builders (`_open` and `_open_web_tool_round`). `_HttpLlmStream._iterate` is one async place for all six.
- Build a copy for each request, so the tool-loop conversation is not mutated.
- Skip Anthropic `tool_result` user messages and Responses items with no role.
- State the sync-check cache lifetime and its value before the first check.
- State where the IANA zone name comes from, since `astimezone()` gives only abbreviations.
- Add a check of the Pi's time zone to §1.6.

**[P3] §1.1, scope to cut:**
- "A request without a user message gets a user-role message". Core and consolidation always send one, and Responses and Anthropic currently raise on system-only input.
- To get C1 onto the robot sooner, "tomorrow" and bare-hour forms can also move to a follow-up. That removes most of the time-rule finding. Keep the openings, the number words and "at H PM".

**[P3] §1.1: the news instruction misses native search.** It sits only in the client `web_search` description, so put it in the system text or the web note.

**[P3] §2, for the amendment:** with provider-native search, search and a changing tool call can happen inside one response. "Once a turn has used a web tool" cannot protect that case. Do not offer changing tools in a request that offers native search.

**Checked**
- **Request paths:** the three providers' plain, native-search, tool-round and fallback paths, and consolidation. I found no other model request path in `src`.
- **Matchers:** stop handling and movement matching run on the raw transcript before the persona grammar. The plan's limit keeps relaxed text away from them, provided the shared function never reassigns `transcript`. `movement_store.py` also calls `parse_persona_command` to reserve phrases, and I see no safety problem there.
- **Other clashes:** I found none between the date line and the tone reminder, web filler or history trimming. The cache cost in tool rounds is negligible.
- **Direction and order:** C2 to C4 are reasonable, apart from the §2 note.
- **Limits of this review:** I read the code only and ran no test suite. I did not check provider wire rules against vendor documentation.

SIGN-OFF: REJECTED — the abilities text would report successful requests as failed (P1), and the prompt budget, reminder text handling and time rules are not yet safe to build from (P2).
