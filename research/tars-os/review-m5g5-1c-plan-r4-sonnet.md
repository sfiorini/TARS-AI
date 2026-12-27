# 1C plan R4 Sonnet

**1C plan review, round 4 (fixes only), `7377780..6573745`: the round 3 point is closed, and I found no new P0, P1 or P2.**

**Round 3 point (Sol P2, Sonnet P3): closed**
- A note now counts only if the value read runs to its last word (line 429).
- The new table row (line 462) covers Sol's case, the edited note "I work as a nurse, and the bike code is 4512", and requires the note to stay.
- At `53afec9` that note still reads as job = "nurse", with "4512" left over, so the new rule excludes it. Sonnet's comma case is excluded the same way.
- "I like jasmine tea" still reads to the last word, so line 461 still holds.
- The history line at line 745 matches the two round 3 reports.

**Findings**

`[P3]` **Line 429: "runs to the last word" could be built as a string-ending test.**
- **Reason:** the parsers return only the value as a string, not where it sits in the note. An implementer might check that the note ends with the value.
- **Case:** a note edited on the page to "I work as a nurse, but my partner is not a nurse" reads as job = "nurse" and also ends in "nurse". With an ending test, a misheard "Forget that my job is …" would ask only about the job, and a yes would also end the part about the partner. It takes an unusual hand-edited note.
- **Proposed text:** after "runs to the last word of the note" add "(it is the whole rest of the note from where the value begins; a note cut short and only ending in the same word does not count)".
- **Related:** read literally, the rule also excludes "I am 40 years old" (value "40") and "my birthday is March 3rd" (value "March 3"). The result is only "no saved fact like that" and nothing is lost, so I would leave it.

**What I checked**
- **Diff and reports:** the whole diff, both round 3 reports and section 1C.
- **Code:** `_statement_reading`, `forget_form`, `plan_forget`, the statement and remember parsers and the job value cutter at `53afec9`.
- **Probes:** read-only calls on about 20 note sentences.
- **Questions (a) and (c):** the diff changes no reminder or opening rule.

I ran no test suite and changed nothing in the repository.

SIGN-OFF: APPROVED — the round 3 point is closed and the fix adds nothing blocking; one P3 on how the last-word rule could be built.
