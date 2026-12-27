# M5-G5 C2b code review R6 (Sonnet)

I've finished the checks (the old-versus-new comparison and the 11 C2b test files), and I'm writing up the findings now.

**C2b code review round 6, `1fab3df` to `edbd00b`**

No P0, P1 or P2.

**[P3] A dash with a space only after it no longer ends a bare lead time** ([memory_rules.py:863-864](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/src/tarsos/memory_rules.py:863))
- **Reason:** the old lookahead `\s*[,\u2013\u2014]` accepted "8 PM— call". The new `_TIME_SEP` needs white space before an en or em dash, or a letter directly after it. Plan 1B.3 says a lead-word time followed by "a dash" starts a time.
- **Failure case (run at 3:00 PM):** "Remind me around 8 PM— call Bob in 10 minutes." was refused on `1fab3df`. On `edbd00b` it is stored for 3:10 PM with the task "around 8 PM— call Bob". The en dash behaves the same way.
- **Why only P3:** the sentence needs two conflicting times and unusual punctuation, and the reply reads the stored time back. The leading form "at 8 PM— call Bob" is refused on both commits.
- **Fix:** add `|[\u2013\u2014](?=\s)` to `_TIME_SEP`, with one test row. `_REST_SEP` can stay as it is.

**(a) Round 5 findings**
- **Sol's P2 and Sonnet's matching P3:** closed. "Remind me around 8 PM - call Bob in 10 minutes" and the "- to call Bob" form get the fixed reply.
- **Sonnet's P3 on the plan's examples:** closed. They now follow the two-times rule, introduced by "for example".

**(b) Regressions**

I compared 11,951 generated sentences on both commits with `parse_remind`, `reminder_attempt` and `reminder_question`. 1,296 differed, all in `parse_remind`:
- **Newly refused:** a bare lead time followed by " - ", " -" or " -- ". This is the intended change.
- **Newly stored:** the dash-then-space case above.
- **Also newly stored:** ranges joined by a dash, such as "about 8 PM–9 PM …". They are now task text. This fits the rule that a joined dash counts only before a letter.
- **Attempt and question results:** no changes.

**(c) Cancel and stored time**

The only code change is the pattern behind `_two_times`, which only `parse_remind` uses. So the cancel, read and answer paths are unchanged, and nothing new can cancel without a yes. In the dash case, the reminder is stored at the end time, which is what the reply should read back. I did not run a full dialogue for that sentence.

**What I ran:** the eleven `tests/test_m5g5c2b_*.py` files, one at a time, with no failures. `git diff --check` was clean and the checkout stayed unchanged. I did not run the full suite, mypy or ruff.

SIGN-OFF: APPROVED — the round 5 P2 is closed, and the one remaining point is a non-blocking P3 on a constructed sentence.
