# 1C plan R3 Sonnet

**1C plan review, round 3 (fixes only), `a9af077..7377780`: every round 2 point is closed, and I found no new P0, P1 or P2.**

**Round 2 points**
- **Sol P2, a note that says more than the question names:** closed. A note now counts only when the whole note is one sentence read as that one fact, and line 152 has the mixed-note row with "the note stays".
- **Sol P2, the leading zero:** closed. The new spellings without AM or PM follow §1B.2, and "08:30" and "08.30" select the morning one (line 146). This matches `_bare_hour` in the code.
- **Sol P2, results of the transcript list:** closed. Set, fixed refusal, cancel with its stored reminder and question, and no command cover the outcomes in `forms/out.txt`, including "Cancelled the reminder at 8.30 p.m." as no command.
- **Sonnet P3, a bare number:** closed by "A bare number is still no time". "At 8" stays a cancel time under §1B.2, because it is not a bare number.

**Findings**

`[P3]` **Line 429: a single sentence can still be read with its tail cut off.**
- **Reason:** `_statement_reading` falls back to the structured remember forms, and the job form cuts the value at a comma or "but". I ran it at `53afec9`. "my job is nurse, the bike code is 4512" is one sentence and reads as job = nurse. "I work as a nurse but the safe code is 1234" does the same.
- **Case:** such a note is stored, the owner's "Forget that my job is …" is misheard, the question names only "nurse", and a yes also ends the code. An implementer who checks "one sentence and a structured reading" would build this, although the line's own intent ("the whole note", "also when a part of it says such a thing") forbids it.
- **Why only P3:** by voice, `remember that …` saves these sentences as a job fact, not as a note. It needs a note written some other way, such as an edit on the memory page.
- **Proposed text:** after "exactly this one fact" add "(nothing of the note is left out of the value read: "my job is nurse, the bike code is 4512" does not count)", and add that note to the row on line 152.

**What I checked**
- **Diff and reports:** the whole `a9af077..7377780` diff against both round 2 reports.
- **Plan:** the changed lines against 1C, its table, §1.4, §1.5, §1B.2, §1B.3 and §3B.3.
- **Code:** `_statement_reading`, `plan_forget`, the statement and remember parsers, and `_take_time` / `_bare_hour`. I probed the note readings with read-only calls.
- **Transcripts:** the recogniser output, against the exit gate's result kinds.
- **Questions (a) to (c):** the changed text gives no new way to set a wrong time, change a task text or start a command from an ordinary sentence. The only gap on ending a fact is the P3 above.

I ran no test suite and changed nothing in the repository.

SIGN-OFF: APPROVED — all round 2 points are closed and the fixes add nothing blocking; one P3 on a truncated note reading.
