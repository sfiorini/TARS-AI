# M5-G5 C3b plan review R1 (Sonnet)

**Findings: section 3B at `beb8427`, round 1**

**[P1] Lines 535, 540, 542: a statement that was just said cannot be forgotten, and it appears afterwards**
- **Reason:** C3a automatic forms (`likes`, `location`, `pet` and so on) are stored only by consolidation. That runs after 600 s idle or at the scheduled hour. Forget searches "only active facts".
- **Case:** "I live in Ballas." (misheard), then "Forget that I live in Ballas." TARS says "I have no saved fact like that." Consolidation later stores Ballas. No ended row exists, so line 542 does not stop it. "Forget that." also goes to the model, because the previous turn stored nothing.
- **Text:** "Before forget looks for a fact, the automatic forms are applied to every turn not yet consolidated, by the same function and checks as consolidation; (a) to (d) then see those facts."
- **Rows:** add the case above, and "I like tea", "Forget that.".

**[P2] Line 523: "cancel it" means yes on a name or forget question**
- **Reason:** "Answers yes and no" as in 1B.2 includes the yes forms "cancel it/them" and "delete it/them".
- **Case:** "Should I call you Tom from now on, instead of Stefano?" "Cancel it." The name becomes Tom. A bare "cancel" on a forget question would also say 1B.2's "Say yes to cancel it…", and 3B.3 does not say otherwise.
- **Text:** "Name question: yes is yes, yeah, yep, yup, yes please, do it; cancel, cancel it and never mind are no. Forget question: the same yes forms, plus forget it after yes ('yes, forget it'); cancel and cancel it are no." Add rows.

**[P2] Line 527: consolidation can set a name the owner never confirmed**
- **Reason:** It "creates one when none is active". A declined or misheard name turn is still unconsolidated. The newer-fact check does not block it, because the ended name row has an older source.
- **Case:** Stefano is stored. "My name is Tefamo." "No." Then "Forget my name." "Yes." Consolidation reads the Tefamo turn, finds no active name, and creates Tefamo. Line 542 blocks only an equal value.
- **Text:** "Consolidation creates a name only when the owner has never had a name row, or only from a turn newer than the last one ended."

**[P2] Line 543: the running summary keeps the forgotten sentence**
- **Reason:** The summary is a stored string of entries with no turn ids (`_refresh_session_summary`, `upsert_session_summary`). Switching off an index row changes nothing in it, and recall shows that string.
- **Case:** The source turn has left history and is in the summary. After the yes, "What do I like?" still shows `User: "I like tea"`. One builder rebuilds the summary; another only filters new entries.
- **Text:** "The yes deletes the stored session summaries in the same transaction; the next refresh builds them again from turns with an active index row."

**[P2] Line 535: "forget that …" misses facts saved by "remember that …"**
- **Reason:** The remember parser only matches text beginning with "remember". "Remember that I like tea" is stored as `note` = "I like tea", not `likes`. "Remember that I don't like X" is stored as `dislike`, not `dislikes`. If a builder prefixes "remember that", the free-note rule reads every statement, so (c) never runs.
- **Case:** "Remember that I like tea." "Forget that I like tea." (a) reads `likes`, finds none and says there is no such fact. The note stays recited.
- **Text:** "(a) fits, among active facts, any one that either a §3A.1 form or the parser on 'remember that STATEMENT' would have written, with `dislike` and `dislikes` counted as one; a note fits when its value equals the statement."

**[P2] Line 531: opposites miss the remembered dislike**
- **Reason:** "Remember that I don't like tea" writes `dislike`. The rule names only "likes" and "dislikes".
- **Case:** likes tea is stored. After that sentence both stay.
- **Text:** "`dislike` (remembered) counts as dislikes; the rule applies on every path that writes either."

**[P2] Line 537: ordinary sentences get a memory reply**
- **Reason:** Any "forget WORDS" with a content word becomes a forget form, and no match gives a fixed reply.
- **Case:** "Forget about it." or "Forget about the weather, tell me a joke." TARS answers "I have no saved fact like that."
- **Text:** "(c) is a form only when at least one active fact fits; otherwise the sentence goes to the model with the note that nothing was forgotten." Keep the fixed reply for (a) and (b).

**[P2] Lines 541–542: deleting the history row lets the fact return**
- **Reason:** The ended row is the only block against relearning, and line 541 invites deleting it.
- **Case:** "I like tea" is said twice and the second turn is not yet consolidated. The owner forgets it, then deletes the row on the memory page. Consolidation reads the second turn and stores tea again.
- **Text:** With the P1 fix: "the yes also marks as read, for facts, every pending turn that states the forgotten value". Otherwise state that deleting the history row allows relearning.

**[P3] Line 541: the reply claims more than happens**
- Other sentences stay recallable, such as a second "I like tea" or TARS's own read-back.
- **Text:** "Okay, I removed that from my saved facts: your job is nurse. Things said in conversation may still come up."

**[P3] Lines 531 and 566: row and rule differ**
- "Never ends a newer statement" still allows writing the old `likes` beside `dislikes`, while the row expects only `dislikes`.
- **Text:** "An older turn whose opposite is newer writes nothing."

**[P3] Smaller gaps**
- Line 526: "says more than that" needs a definition. Say whether "My name is Tom, thank you." or "My name is Tom." said twice gets a question.
- Line 527: the §3A.3 row "My name is Tom | as today" and the "our name is Tom" row also change.
- Line 528: say which turn is the `source_turn_id` of a name written by a yes. It decides what "forget that" silences.
- Line 544: reminders veto only a confident other speaker's yes, not the request, so "as for reminders" is wrong for the request. Say whether a vetoed request gets silence, a fixed reply or the model.

**Cost:** Nothing large needs cutting. The narrower (c) above is enough, and (d) is small and worth keeping for "remember that …".

**Accepted by design, not raised:** an unconfirmed speaker's yes counts; other sentences stay recallable; a newer opposite or single value replaces the old one without a question.

**Checked:** 3B against 1B, 3A and the outcome table. On `claude/m5-g5-c3a`: the remember and identity parsers, consolidation, fact supersede and delete, session summary, episode recall and the core memory phase. On the C2b code, only the reminder answer flow in core; `reminder_dialog.py` and `gate.py` were not opened, so answer forms are judged from the 1B.2 text. This was a read-only review with no tests run and no changes to the repository.

SIGN-OFF: REJECTED — one P1 (a just-said fact cannot be forgotten and is stored later) and seven P2 on answer forms, name creation, summary copies, remembered facts, ordinary sentences and relearning
