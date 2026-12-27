# M5-G5 C2b code review R2 (Sonnet)

Round 2 review of `5209619`: both P2s below block approval.

**[P2] A foreign letter now stops a sentence from being a read or cancel form**
- **Where:** `src/tarsos/reminder_dialog.py:86-91`, with `_quoted_or_foreign` at line 71.
- **Reason:** §1B.2 makes a letter outside a–z disqualify only an answer. For read and cancel forms, only a quotation mark disqualifies. `_sentence` applies both rules to all three. Fix list point 5 pointed to the plan for this.
- **Failure case:** with "call José" stored, "Cancel the reminder to call José" gives `cancel_form` = None and goes to the model. On `dea4852` it selected that reminder and asked for a yes, because "é" was dropped on both sides. "…about the café" and "…to email Zoë" fail the same way. The owner has to pick the reminder by time or "next" instead.
- **Tests:** they lock in the wrong behaviour: `tests/test_m5g5c2b_review3.py:171` (the `\u043e\u043a` row) and the property assert in `test_m5g5c2b_dialog.py`.
- **Fix:** refuse quotation marks for all three, and apply the foreign-letter check only in `reminder_answer`. Add a row that cancels "call José" by name.

**[P2] The two-times rule misses other whole time phrases and delays**
- **Where:** `src/tarsos/memory_rules.py:1215` (`_TASK_LEAD_TIME_RE`).
- **Reason:** it knows only `[tomorrow] at <set-time token>` and a parsed delay. §1B.3 says "a whole time phrase or delay", and §1B.2 counts "at 8", "at 8 o'clock" and "at eight PM" as time phrases.
- **Failure cases** (3:00 PM; all stored for 3:10 PM, same as `dea4852`):

| Sentence | Stored text |
|---|---|
| "Remind me at 8 o'clock to call Bob in ten minutes" | "at 8 o'clock to call Bob" |
| "Remind me at eight PM to call Bob in ten minutes" | "at eight PM to call Bob" |
| "Remind me at 8 to call Bob in ten minutes" | "at 8 to call Bob" |
| "Remind me tomorrow at 8 to call Bob in ten minutes" | "tomorrow at 8 to call Bob" |

- **Same gap with the time at the end:**
  - "Remind me at 8 to call Bob tomorrow at 9 AM" is stored for tomorrow 9:00 with "at 8 to call Bob".
  - "Remind me in a few minutes to call Bob at 8 AM tomorrow" is stored for tomorrow 8:00.
- **Effect:** this is the round-1 wrong-time finding in another form. The reply does name the stored time.
- **Fix:** build the leading-phrase check on the shared clock recogniser (`CLOCK_NUMBER_RE` with optional am, pm or o'clock, after `[tomorrow] at`) and include "in a few <unit>". Add these as rows.

**Checked and fine**
- **Round 1 findings:** the other fixes hold for the sentences tried: tomorrow plus a day part, joiners, dashes, quoted answers and forms, the 8pm and invalid-time selectors, and number words after "about/of".
- **Two times:** the cases with a set-time token or parsed delay are now refused in the delay, time, tomorrow and "set a reminder" forms.
- **Old against new:** I compared `dea4852` and `5209619` on about 160 sentences. Apart from the first finding, the differences I saw follow the contract.
- **Cancel without a yes:** I saw no new path. The changes to answers only make them stricter.
- **Changed tests:** FN03–FN05 and RC04 now drive a real wake, a barge-in and a tap. The midnight move happens during the pending-row read. SE rows are as named.
- **Test run:** the eight `test_m5g5c2b_*.py` files pass, run one at a time. I did not run the full suite, mypy or ruff. The checkout stayed clean.

SIGN-OFF: REJECTED — two P2: foreign letters break read and cancel forms against §1B.2 (a regression from dea4852), and the two-times rule misses whole time phrases such as "at 8 o'clock", so those are still stored at the trailing time
