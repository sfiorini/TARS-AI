# 1C plan R2 Sonnet

**Review of section 1C at `a9af077`, round 2 (fixes only).** Every round 1 point from both reports is closed. I found no new P0, P1 or P2.

**Round 1 points**

| Point | How it is closed |
|---|---|
| A note that reads as a property | It counts, also when it stands alone, as the orchestrator decided. It is said as that reading, the yes checks and ends it, and the table has a note-only row. This fits `_statement_reading` and `plan_forget` in the code. |
| Noon and midnight in the guards | They are clock phrases in "two times" and "about / of", with table rows. In the code's parse order the expected results can be built: the "at noon … in ten minutes" refusal, and "at noon tomorrow … at 9 PM" as Monday noon. |
| The "not parsed" reply | It now gives a clock example and a delay example, and no longer asks for an AM or PM already said. |
| Grammar against table | The hour and minute hyphen is allowed, and the test rule now compares with the same time written as "h:mm AM/PM". |
| P3s | Each is in the text or the table: the cancel minute forms, the 8:30 AM/PM pair, settings reads, the quoted reply for long values, expected results for the 80 transcripts, the midnight cancel row and the owner's exit sentence. |

**Findings**

`[P3]` **Line 421: "every minute form of the list above" includes "none".**
- **Reason:** the list on line 413 begins with "none". §1B.2 and the code (`_take_time`) say a bare number is not a time.
- **Case:** "Cancel the 8 reminder" is not a cancel form today. One implementer could now read "8" as a time that fits both halves of the day. Nothing is lost either way, because a yes is still asked.
- **Proposed text:** "every form with minutes or o'clock of the list above, without AM or PM … ; a bare number is still no time."

**What I checked**
- **Diff:** all of `e54f7ab..a9af077`, against both round 1 reports.
- **Plan:** 1C against 1.4, 1.5, 1.6, 1B and 3B.
- **Code at `53afec9`:** the reminder set and cancel parsers, the two-times and "about / of" checks, the openings, the statement readings and the forget plan.
- **Transcripts:** the recordings' output file.
- **Questions (a) to (c):** the changed text gives no way to set a wrong time, change a task text, or end a fact without a yes to a question that names it. It starts no command from an ordinary sentence.

I ran no tests and changed nothing in the repository.

SIGN-OFF: APPROVED — every round 1 point is closed and the fixes bring nothing blocking, only one P3 wording point.
