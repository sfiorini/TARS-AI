# M5-G5 C2a plan review R1 (Sonnet)

**Plan review, M5-G5 C2a, round 1, commit 47d9002: rejected, with six blocking findings.** The first one means a spoken "yes" would mostly be thrown away on the robot.

### Findings

**[P2] 1A.4, 1A.6: the answer never gets past the speaker gate.**
- **Why:** a follow-up turn is admitted only on a confident speaker match, or while no voice anchor was ever enrolled and there are at least 2 words, or as an answer to an armed question (`gate.py:accept_followup`). A match needs at least 1.2 s of voiced audio (`speaker.py:77`).
  - Fixed replies send `question=None` (`core.py:3911`), so no question is armed.
  - Even if armed, the answers are derived from the question's wording. "Did you mean…?" allows only yes/no forms, not "correct", "right", "do it", "never mind", "cancel" or "yes, that's right". "What number…?" and "Which setting…?" allow nothing.
  - The armed window is 2.5 s, checked after speech and transcription have finished. The follow-up window is 4 s to start speaking, after which the conversation closes, so "30 seconds" cannot happen.
- **Case:** the owner wakes TARS (anchor enrolled), says "set your unit to 75%", then "yes". The verdict is unknown, the turn is silently rejected and nothing changes. "forty" and "humor" fail the same way. The planned core tests with a fake TTS would still pass.
- **Proposed text:** "Each settings question is armed through the end frame and `PendingQuestionAsked` with an explicit answer list: the yes and no phrases of 1A.4, the six dial names, numbers 0 to 100 (digits and words, with or without 'percent'), and 'no, <number or name>'. The window for these questions covers speech that starts inside the 4 s follow-up window, plus transcription. The pending question ends with the conversation (delete '30 seconds'). The gate admits a short answer from any voice not confidently mismatched; this is accepted." Add rows that run through the reducer and gate with an enrolled anchor and an unknown verdict.

**[P2] 1A.3: ordinary sentences get a settings question.**
- **Why:** "setting, no usable number" and "number and percent, no setting" require no set-opening. The set-opening list only restricts heard-as names, and its position is never defined.
- **Cases:**
  - "I love your sarcasm." leads to "What number should sarcasm be?"
  - "I'm 100 percent sure." and "The print's at 75 percent." lead to "Which setting…?"
  - "What's 40 percent of a number?" passes too, because only "what" is refused, not "what's". "isn't", "can't" and "won't" also pass.
- **Proposed text:** "A question is asked only if, after the natural openings, the sentence starts with a set-opening ('turn … up/down' included). Exceptions, matching the whole sentence: 'from you to N percent' and 'and <name> to N percent'. 'what's', 'isn't', 'can't', 'won't' and 'cannot' are refused like their long forms." This keeps both table rows. "I'm sorry, I meant to set…" needs "I'm sorry, I meant to" as an allowed opening.

**[P2] 1A.3: the question steals reminder and memory sentences.**
- **Why:** the persona step runs before the reminder step. The refused word is "reminder", not "remind" or "remember".
- **Cases:** "Remind me to charge it to 80 percent." asks "Which setting…?". "Remind me in 10 minutes about humor" is taken as a setting.
- **Proposed text:** "The unsure grammar never matches a sentence for which `reminder_attempt` or `is_remember_request` is true." The finding above also covers these if the set-opening must come first.

**[P2] 1A.6 against 1A.3: two rows cannot pass as written.**
- "I'm sorry, I meant to set your new more to 75%." is 11 words (12 with "%" spelled out), but the limit is 10. It would go to the model.
- "set your sartana before you present." has no "percent", and a heard-as name requires it. It would go to the model, not ask sarcasm 40.
- **Proposed text:** "The 10-word limit counts after the openings, including 'I'm sorry, I meant to'. A heard-as 'to forty percent' phrase counts as 'percent'."

**[P2] 1A.2, 1A.7 exit: the owner's test can run on the wrong recogniser.**
- **Why:** the default stays Whisper, and the unit line changes only *after* the owner accepts Parakeet by voice. Nothing says how the test version selects Parakeet. The later unit edit also comes outside the "final review of the same commit".
- **Proposed text:** "The test install sets `TARS_STT_PROVIDER=sherpa-parakeet` and `MemoryMax=2G` in a temporary drop-in, and the log line 'STT provider ready: sherpa-parakeet' is checked before (b) and (c). After acceptance the unit line is committed, and that commit is the one reviewed and installed."

**[P2] 1A.4: two behaviours are left to the implementer.**
- **Heard-as status:** does a name that was spoken in a question, then kept by "no, 50 percent", still count as heard-as (ask again) or as confirmed (apply)?
- **"Yes" to "What number…?" or "Which setting…?":** nothing is complete to apply. It could drop the question, ask again or count toward the two tries.
- **Proposed text:** "A name TARS has spoken in a question and the owner has not replaced counts as exact. A yes to a question with a missing part asks it again and counts as one of the two."

**[P3] 1A.3:** "turn your humor up/down" is a real addition. The existing grammar only has "turn up your humor", so keep both orders.

### What I checked
- **Table rows:** I walked every 1A.6 row through the 1A.3 and 1A.4 rules. Apart from the two rows above, the text rules give the stated result. The answer rows still depend on the gate finding.
- **Stop and movement order:** they run before persona. A plain stop with an idle owner falls through to the persona step, so clearing the question on it has to be explicit; the text already requires that.
- **Replaced turn and write guard:** the existing commit guard covers a turn replaced between the yes and the write. I found no new hole there.
- **Recogniser:** registry, directory override, the five checksums (all 64 characters, not checked against model files), fail-closed loading, memory limit, licence note and rsync exclude. No finding beyond test selection.

I changed no source or docs and made no robot or network calls. One Python import attempt failed on the local interpreter version and may have left ignored bytecode files in the checkout.

SIGN-OFF: REJECTED — short spoken answers are rejected by the speaker gate, ordinary and reminder sentences get settings questions, two outcome rows contradict the rules, and the owner's test is not set to run the new recogniser.
