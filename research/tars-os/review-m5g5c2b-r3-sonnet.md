# M5-G5 C2b code review R3 (Sonnet)

**C2b code review, round 3 (`5209619` to `8df7c41`)**

I found no P0, P1 or P2 issues. The round 2 P2s are closed or answered by a written decision.

**Round 2 P2s**
- **Two times:** "at 8", "at eight PM", "at 8 o'clock", incomplete "tomorrow at 8", "in a few minutes" and the day words are now refused, including the "set a reminder for tomorrow at 8" form.
- **Accented names:** "call José", "café" and "Zoë" can be cancelled by name. "call Jos" does not select "call José", and accented letters still cannot answer a question.
- **"8:30p.m." and "8p.m.":** both work in cancel sentences.
- **"a hundred minutes":** it now gets the fixed reply.
- **Stop button:** this is settled by the written decision. The FN06 row shows the cancellation going through.

**Findings**

**[P3] "exactly at 8 PM" is stored again** ([memory_rules.py:1006](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/src/tarsos/memory_rules.py:1006))
- **Reason:** the old `_TASK_LEAD_TIME_RE` allowed a leading "about", "around" or "exactly", and `_LEAD_TIME_RE` dropped that prefix.
- **Failure case:** "Remind me exactly at 8 PM to call Bob in 10 minutes" gave the fixed reply on `5209619`. It now stores "exactly at 8 PM to call Bob" for 3:10 PM. The same happens with "at 9 PM" or "tomorrow at 9 AM" at the end.
- **Severity:** it is P3 because the sentence is contrived and the reply reads the stored time back.
- **Related, unchanged from before:** "at about 8 PM …" and "Set a reminder for 8 to call Bob in 10 minutes" are also still stored at the trailing time.
- **Fix:** allow an optional `(?:(?:about|around|exactly)\s+)?` at the start of `_LEAD_TIME_RE`, and add a row.

**[P3] A superscript digit now raises an error in the cancel selector** ([reminder_dialog.py:296](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/src/tarsos/reminder_dialog.py:296))
- **Reason:** `_OUTSIDE_WORDS` now keeps Unicode word characters. `"²".isdigit()` is true, but `int("²")` raises.
- **Failure case:** "Cancel the ² reminder" or "Cancel the reminder at ²." raises `ValueError` from `cancel_form`. On `5209619` the character was dropped. The call in `core.py` has no guard around it.
- **Severity:** it is P3 because I don't expect speech recognition to produce a lone "²".
- **Fix:** use `head.isdecimal()` instead of `head.isdigit()`.

**What I checked**
- I read the source and test diffs and the new sentences of section 1B.
- I compared `dea4852`, `5209619` and `8df7c41` on a generated set of set, read, cancel and answer sentences. Apart from the intended fixes, the only changes in behaviour were the two findings above.
- I saw no new way to cancel without a yes, and no stored time that differs from what the reply says.
- I ran the nine `test_m5g5c2b_*.py` files one at a time, and their output showed no failures. The quiet output printed no pass counts. I did not run the full suite, mypy or ruff.
- The checkout stayed clean.

SIGN-OFF: APPROVED — the round 2 P2s are closed or decided in writing; only two P3 edge cases remain
