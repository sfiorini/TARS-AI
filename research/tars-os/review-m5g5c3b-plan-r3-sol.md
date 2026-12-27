# M5-G5 C3b plan review R3 (Sol)

[P2] Lines 528, 541–542, 568. After “My name is Tefamo,” “yes,” and “Forget that,” the last owner turn is “yes,” but the name’s source is the request turn. The selector sends “Forget that” to the model, while the table requires the fixed name reply. Proposed text for line 568: “After a first-time ‘My name is Tom,’ give the fixed name reply. After a confirmed rename, send ‘Forget that’ to the model. Neither opens a question or ends the name.”

[P2] Lines 531–532. Applying the new `dislike`/`dislikes` equivalence to duplicate checks can discard an explicit remember request. Say “I don’t like tea,” let consolidation save it, then say “Remember that I don’t like tea.” If the existing automatic row wins the duplicate check, a later “I like tea” can end it. Proposed text: “An explicit remembered dislike takes precedence over an equal automatic dislike. If only the automatic dislike exists, save the remembered one and end the automatic row in the same transaction.”

[P2] Lines 544–546, 588–589. One yes can now end several rows from different turns, while the cleanup still specifies a single source and answer. If an automatic tea fact and an equivalent remembered note came from different sessions, cleaning up just the source of the spoken match lets the other source and its summary remain recallable. Proposed text: “For every row ended, switch off its source turn and the answer to that turn. In the same transaction, invalidate summaries for all affected sessions and the current session.” Add a two-source, two-session case to the table.

[P3] Line 544. The “you prefer VALUE” template should name the stored property `preference`. “Remember that I prefer quiet mornings” uses that property in the pinned parser. Proposed text: “Render `always`, `never`, and `preference` as ‘you always,’ ‘you never,’ and ‘you prefer,’ respectively.”

The written decisions cover early consolidation and same-ID re-entry. The draft also checks the empty name slot inside the insert transaction, excludes names from every forget selector, removes bare “Forget it,” blocks equal likes from both voice paths, and clears prompt history before the write. I checked the delta against both round-two reports, §§1B and 3A, and the pinned reminder and memory code. This was a read-only review. No tests were run.

SIGN-OFF: REJECTED — The confirmed-rename table conflicts with the selector, and the duplicate and recall-cleanup rules leave gaps for remembered dislikes and grouped forgets.
