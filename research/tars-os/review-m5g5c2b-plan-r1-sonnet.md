# M5-G5 C2b plan review R1 (Sonnet)

**Plan review, M5-G5 C2b, round 1 (b7224b7, section 1B). No P0 or P1. Ten P2, listed below.** Line numbers refer to `docs/plans/2026-12-25-m5-g5-conversation.md`.

**Checked:** §1B against §1.3 to 1.6 and §1A. I read the C2a code: core turn order, question hold, reducer and gate rule (c), answer forms, store reminder methods, poller, parser, openings and the abilities text. I also ran sample sentences through the current parsers. It is buildable: the question mechanism generalises to a `reminder-` prefix, and the guarded cancel needs one new store method.

## Findings

**[P2] L343: a missed read or cancel sentence reaches a model that is told it can do both.**
- **Reason:** the plan only says the abilities text lists read and cancel. The current "never say you changed or set" rule does not cover cancelling or reading.
- **Case:** "Cancel all of my reminders" matches no form. The model answers "Done, I cancelled them", and they all still fire. "Do I have any reminders for tomorrow?" can get an invented list.
- **Proposed text:** "Reading and cancelling are handled before a message reaches you. If one reaches you, nothing was read or cancelled and you cannot see the reminders: say so, give the example 'What are my reminders' or 'Cancel my next reminder', and never say you cancelled one or name one as pending." Remove "You cannot yet list or cancel", keep the 1,000-character limit, and note that row 143 is superseded.

**[P2] L327 and L332: the natural answers to a cancel question do the wrong thing.**
- **Reason:** in C2a, "cancel" is a no form, and "yes, cancel it" is not an answer at all.
- **Case:** "Cancel the reminder at 8 PM, check the oven?" Answering "Cancel" gets "Okay, I keep it." Answering "Yes, cancel it" goes to the model, which sees the question in history and is likely to confirm a cancel that never happened.
- **Proposed text:** "For a reminder question, 'yes cancel', 'yes cancel it/them', 'yes delete it/them' and 'cancel it/them' are yes. A bare 'cancel' is not a no: TARS says 'Say yes to cancel it, or no to keep it.' once and keeps holding the question."

**[P2] L327: a reminder can be cancelled without the owner's yes.**
- **Reason:** gate rule (c) admits a short answer from an UNKNOWN speaker. §1A records that risk as accepted for settings, which can be set back. A cancelled reminder is simply missed.
- **Case:** "Cancel all 5 reminders?" is asked, the television says "Okay" or "Right" within the window, and all five are gone. Row 356 tests only a confident other speaker.
- **Proposed text:** "For a reminder question an unconfirmed speaker's answer counts only if it begins with yes, yeah or yep, or is 'do it'; 'okay', 'right' and 'sure' need MATCH. The remaining risk is accepted." If you would rather keep C2a's set, write that acceptance here and in the table.

**[P2] L320 to L323: ordinary cancel sentences get a false "I have no such reminder."**
- **Reason:** (d) takes every word after to/about/for as task text. Openings and "please" are stated for reading (L315) but not for cancelling.
- **Cases:** with R1 and R2 pending, all of these say there is no such reminder, though there is one:
  - "cancel the reminder for 8 PM"
  - "cancel the reminder to call Bob tomorrow at 8 AM" (repeating what TARS just read out)
  - "cancel the reminder for tomorrow"
  - "cancel the reminder about Bob, please", if "please" is not removed
- **Proposed text:** "Openings and a trailing please are removed, as in 1B.1. 'At/for TIME' is (c). A time or day phrase at the end of WORDS ('at 8 PM', 'tomorrow', 'today') is not a content word: it narrows by time or date. A day word alone ('for tomorrow') selects that date."

**[P2] L322 and L361: "same clock time" and the 8 o'clock row disagree.**
- **Reason:** the row says "not parsed as a time", yet replies "I have 2 like that". No rule produces that. "At 8" and "at 8:00" without AM or PM are undefined too, and §1.5 reads "8:30" as 08:30.
- **Case:** one builder matches both 8 AM and 8 PM. Another sends the sentence to the model, or says there is no such reminder.
- **Proposed text:** "For cancelling only, 'N o'clock', 'at N' and h:mm with h from 1 to 12, no AM/PM and no leading zero, match both halves of the day. One match asks the question; two give 'I have 2 like that'."

**[P2] L338: "the day after tomorrow" can be stored for tomorrow.**
- **Reason:** "tomorrow" sits right before or after the time, so the new form claims it.
- **Case:** "Remind me to call Bob the day after tomorrow at 8 AM" is stored for tomorrow with the task "call Bob the day after". "A week from tomorrow at 9 AM" fails the same way. Today both are refused.
- **Proposed text:** "'Tomorrow' preceded by after, from, before, until or since is not parsed. The §1.5 for/about/of exception wins: 'for tomorrow at 9 AM' stays task text." Add rows for these.

**[P2] L338 and L372: "tomorrow" said just after midnight.**
- **Case:** at 00:30 the owner says "remind me tomorrow at 8 AM", meaning after sleep. It is stored 31 hours ahead. The reply "tomorrow at 8:00 AM" sounds right, so the miss goes unnoticed.
- **Proposed text:** "From 00:00 to 03:59 the date stays the next calendar date, but the reply names the weekday and date." Add a row.

**[P2] L316, L324, L329 and L350: the time format contradicts itself.**
- **Reason:** the plan says to use the day words of `reminder_reply` through one shared function. That function says "8:00 PM". Every fixed text and row here says "8 PM".
- **Case:** two builders produce different exact strings, and one of them fails the table.
- **Proposed text:** either write "8:00 PM" throughout, or say "read and cancel replies drop ':00'; the set confirmation is unchanged".

**[P2] L338: "add a reminder" and "create a reminder" are not said to be reminder attempts.**
- **Reason:** `is_remind_attempt` currently knows only "remind" and "set a reminder".
- **Case:** "Add a reminder to call Bob tomorrow" does not parse. One builder gives the fixed reply. Another lets it reach the model, which may claim it was set.
- **Proposed text:** "'Set/create/add a reminder' is an attempt whether or not it parses: fixed reply, never the model." Add an unparsed row.

**[P2] L342: "a yes or no is not recorded alone" can be read two ways.**
- **Reason:** it can mean never recorded, or recorded together with the outcome.
- **Case:** if the outcome is not recorded, history ends at "Cancel …?". "Did you cancel it?" (row 366) then goes to a model that cannot know.
- **Proposed text:** "The yes or no and its fixed outcome reply are recorded as one fixed turn, in history and memory."

**[P3] L336:** this replaces §1.5's "and" rule and row 140 for "an hour and a half", so say so. Also give the exact compound grammar (is "an hour and 10 minutes" one delay?).

**[P3] L325:** two reminders with the same clock time, such as duplicates or the same hour on two days, cannot be told apart by "say the time". Suggest "or say cancel the next one". Nothing is lost, and the web page works.

**[P3] L322 to L332:** "Cancel all 1 reminders?" needs a singular form. Say "pending time reminders", and give the reply for a failed read during a cancel.

**[P3] L338:** for "tomorrow at TIME" in a repeated autumn hour, say the first pass is used.

SIGN-OFF: REJECTED — ten P2 points: missed or answered cancel sentences can end in a false confirmation or false denial, an unconfirmed "okay" can delete reminders, "day after tomorrow" and after-midnight "tomorrow" can fire on the wrong day, and several rules contradict the table or can be built two ways.
