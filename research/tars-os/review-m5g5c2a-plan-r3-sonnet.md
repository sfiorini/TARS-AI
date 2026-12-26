# M5-G5 C2a plan review R3 (Sonnet)

**Plan review, M5-G5 C2a, round 3 (68fbda7): one blocking finding.** The round 2 findings are closed, apart from a contradiction left in the new normaliser rule.

### Findings

**[P2] 1A.3 "One normaliser": the rule removes punctuation and also says to keep signs and decimals.**
- **Reason:** the first sentence removes "hyphens and all punctuation", which includes a minus sign and a decimal point. Step (4) then says "signs and decimals kept", but by then they may already be gone. This normaliser serves the gate and the answers, and an answer with an exactly heard name is applied with no yes.
- **Case:** TARS asks "What number should humor be?" and hears "7.5", or "-50". Stripped literally, these become "75" (or "7 5") and "50". "75" or "50" is a valid VALUE alone, so it passes the gate and is stored without confirmation. No 1A.6 row would catch this, because the decimal and sign rows are all full commands that the exact grammar handles.
- **Proposed text:** "Punctuation is removed, except a point or comma between two digits and a minus or plus directly before a digit. A hyphen between letters becomes a space. A VALUE with a sign or a decimal is not an answer." Add a row: question open, "7.5" / "-50" / "minus five", nothing changed.

**[P3] 1A.3 normaliser, order (1): "Okay, yes." can be read as no answer.**
- The standalone answer is looked for "before openings are removed", and step (5) lists only the patterns.
- **Proposed text:** "Answers are looked for in the whole text, and again after steps (2) to (4)."

**[P3] 1A.4: "other sentences of the owner (rule (a) or (b))" is slightly too narrow.**
- Under rule (b), in a session that never enrolled an anchor, any voice gets the longer window.
- **Proposed text:** "other sentences admitted by rule (a) or (b)".

### What I checked
1. **Round 2 closure:**
   - **New commands through rule (c):** closed. It now admits only answers, and the UNKNOWN replacement-command row says nothing changes.
   - **Pattern order and D:** closed. A to E are tried in order, and D excludes setting names and numbers.
   - **One deadline:** closed. The reducer decides once through `answers_question_id`. This fits `_decide`, which knows the time and clears the question on admission. The wider 4 to 10 s window is stated as accepted.
   - **Normalising and name origin:** number words, "Yes, that's right", "okay" and the replacing name's origin are closed, apart from the P2 and first P3 above.
2. **Rules against rows:** the changed rows (both commands with MATCH, the UNKNOWN command, the decision at 19 s) agree with the new rules. So do the existing answer rows under the narrower rule (c).
3. **New ways to store an unconfirmed value:** the only one I found is the P2. Dropping the "same session, next turn" condition from core's record opens none. The reducer drops the question on admission or abort, and core takes the record on every admitted turn.

This rests on reading the plan, the diff and the reducer, gate, core and persona code. I ran no code and changed no files.

SIGN-OFF: REJECTED — the normaliser as written can turn a decimal or negative answer into a whole number that is stored without a yes.
