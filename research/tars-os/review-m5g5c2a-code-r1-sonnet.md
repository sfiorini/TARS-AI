# M5-G5 C2a code review R1 (Sonnet)

Findings, round 1, commit 6d6bc53 (base 47d9002). No P0 or P1.

**[P2] `src/tarsos/settings_dialog.py:492-493`: questions are asked back as settings commands after an opening or lead.**
- **Cause:** the question-word guard reads `words[0]` of the unstripped text. `strip_openings` and `_strip_leads` then remove "Tars", "Okay" or "So", and pattern F accepts "is your" as its "one or two words of any kind".
- **Cases (reproduced, no open question):**
  - "Tars, is my sarcasm at 50 percent?" gives "Did you mean sarcasm 50 percent?"
  - "Okay, is your humor at 90 percent?" gives "Did you mean humor 90 percent?"
  - "So is your humor 75 percent?" and "Isn't your humor at 60 percent?" do the same.
  - A following "yes" or "right" changes the setting.
- **Contract:** 1A.3 says a sentence that begins with a question word is not mine. Row N05 passes only because it has no opening.
- **The reverse error:** `_QUESTION_START` also holds can, could, would and will, so "Could you set your unit to 75%" is never mine, although openings should be stripped first.
- **Fix:** apply the guard to the sentence after openings and lead, add isn't, aren't, am, has and have, and add rows with openings.

**[P2] `settings_dialog.py:589-630` with `:292-295` (amendment, pattern F and the wider "before" forty): ordinary talk asks about a setting, and can get an invented 40.**
- **Cases (reproduced):**
  - "I like your humor before dinner." gives "Did you mean humor 40 percent?"
  - "I miss your honesty before the update" gives honesty 40.
  - "We had empathy before the war" gives empathy 40.
  - "I love your sarcasm, 100 percent." and "It's your humor, 100 percent" ask for 100.
  - "I won't have humor at 50 percent" asks for 50, so this negation is missed.
- **Effect:** nothing changes without an answer. But TARS interrupts normal talk, then holds a question for 18 s that "okay" or "right" applies, from anyone whose speaker verdict is UNKNOWN. So yes, this amendment lets ordinary talk ask too easily.
- **Fix:** both recordings can be kept with a narrower F. Require an OPEN word among the leading words ("set you have …"), or exactly one unknown word followed by "of" ("cature of …"). Allow the open "before …" tail only with an OPEN word. Add these sentences to the negative list.

**[P2] `settings_dialog.py:411-413`: "Yes, humor" to a direction question is not a yes.**
- **Case (reproduced):** "Turn your tumor down." gives "Did you mean humor down?". "Yes, humor." (or "yes, tumor") then gives "What number should humor be?", and the confirmed step is lost.
- **Contract:** 1A.4 says a yes word followed by the NAME of the question is a yes. The shortcut covers only `kind == "complete"`.
- **Fix:** also treat it as a yes for `direction` when the name matches and there is no value. Add a row.

**P3, not blocking**
- `docs/STATE.md:376-415`: the `--delete` rsync exclude lists lack the Parakeet directory, so following them would delete the model on the robot. 1A.2 says to add it everywhere the list appears. Your brief kept STATE.md out of the implementer's scope, so do this before the next deploy from those commands.
- `core.py`: 1A.4 and the comment near line 966 say a new boot clears the held question, but I saw no code for it in the diff. It looks harmless, because a later turn needs a tap or wake, which clears it.
- `core.py:2009-2011`: the new lines sit above the `_on_event` docstring, so it is no longer a docstring. Move them below it.
- `stt.py` with the real Parakeet model on this Mac: 0 or 1 samples raise an ONNX RuntimeError, while 160 samples or more of silence return ''. `audio.py` catches it as a failed transcription. An early return of '' for near-empty audio would match "handled as today".
- "set your humor level to maximum" (also "setting to high") used to get the correction and now goes to the model. Pattern C does not accept "level" or "setting" after the name.

**Checked**
- **Tests:** `test_m5g5c2a_outcomes.py`, `test_m5g5c2a_reducer.py`, `test_settings_dialog.py` and `test_stt_parakeet.py` pass, run one at a time. I did not run the full suite. `git diff --check` is clean.
- **Answer path:** number answers that are out of range or not plain numbers, late yeses, replaced turns, mismatched speakers and a third question all behaved in code or rows as 1A.4 says. A bare name or number from an UNKNOWN speaker can apply while a question is open, which the plan allows.
- **Reducer and core:** the new field defaults to none, other questions keep 2.5 s and 4 s, and a `decide` exception ends the turn through the failure path.
- **Recogniser:** checksums match the plan. A missing model or failed warm load disables hearing, and the default provider is unchanged.
- **Weakened tests:** the changed assertions follow the plan. "humor setting percent" lost its test without a replacement.

SIGN-OFF: REJECTED — questions with an opening are asked back as commands, pattern F and the "before" tail turn ordinary talk into settings questions, and "yes, humor" fails on a direction question.
