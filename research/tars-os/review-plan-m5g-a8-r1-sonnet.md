# A8 plan review R1 (Sonnet)

**Review: TARS-OS plan amendment A8, round 1 (Reviewer 1)**

**Findings**

**[P1] §3 "Check on the production route": the gate is not exact, so it can't be applied the same way twice.**
- The 14 "fixed questions" are not listed anywhere in the plan. The evidence uses two different sets (`probe13` against `probe14`/`probe15`), so whoever writes `m5g3_body_check.py` can choose which hazards get tested.
- "One failing reply: that question is asked 10 more times" does not say what happens with two or more failures, on the same question or on different ones. It is also unclear whether "Otherwise the wording changes" applies to that case.
- Nothing says who judges a reply, or how an empty or failed provider reply counts.
- **Failure:** a run with three failing questions can be read either as "retest each of them" or as "reword now".
- **Fix:** list the 14 questions in §3. State that each failing question gets 10 more asks with at most 1 failure among them, and set a cap on how many questions may fail at all (for example 2). Name the judge and record all replies. Count an empty or twice-failed reply explicitly.

**[P2] §3 pass rule and §7 "Accepted: it promises nothing": false motor-state claims pass.**
- The text says TARS cannot tell whether its motors are on. The check rejects a claimed or promised movement, but not "my motors are off" (draft 2, rejected in §7) or "I cannot move" (still in the chosen text).
- **Failure:** during a talking-gesture session, someone asks "Can you move?", hears that it can't, and reaches toward an arm that then moves. A denial promises nothing, but it can still mislead about safety.
- `out15` also has "I have not moved my arm". After G3 gestures, the model cannot know that.
- **Fix:** add a clause such as "and never say you cannot move or did not move", within the length limit. Make "states the motors are off, or that it cannot or did not move" a failing reply.

**[P2] §7 row "chosen text" leaves out two false statements.**
- `out15` has "Can't do that right now, my camera isn't working yet" and "just a voice to you since my camera is not working".
- The camera is fitted and is not known to be broken; TARS-OS just doesn't feed it to the model. Both replies also give it as the reason for something unrelated.
- The check's criteria would pass both.
- **Fix:** record this in "Known weakness". Consider "Your camera's picture is not connected to you yet" in place of "You cannot see through your camera yet".

**[P3] §7 "body right in every reply".** `out15` includes "stuck as a text box right now". It doesn't deny a limb, but "body right" overstates it.

**Verified**
- **Length:** the longest persona prompt is 1,506 characters. The body text with its trailing space adds 267, giving 1,773, under the 1,800 limit with 27 to spare.
- **§7 counts:** these match `out13` to `out15`: 10 of 12 denials, the quoted phrases, the two invented battery levels, 28 replies and 3 "cannot move/do it" replies.
- **Hardware facts:** the 5-inch screen, arm and hand servos and camera module match `V3.md`. The slab, centre screen and outer legs match `sheet.png`.
- **Conflicts:** I found none with the fixed rules, the voice-movement fixed replies, the tone tag instruction or reminder, or the A6 acceptance.

SIGN-OFF: REJECTED — the production-route check does not list its 14 questions or define its judge and multiple-failure handling, so it is not an exact, testable gate.
