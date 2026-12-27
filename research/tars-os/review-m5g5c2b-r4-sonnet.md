# M5-G5 C2b code review R4 (Sonnet)

**C2b code review, round 4 (`8df7c41` to `7e91329`)**

**[P2] A delay said as "in about …" is still not recognised as a time** ([memory_rules.py:1015](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/src/tarsos/memory_rules.py:1015), also line 1022)
- **Reason:** `_LEAD_TIME_RE` and `_DELAY_SEARCH_RE` require the number directly after "in". The set parser and plan 1B.3 both accept "about", "around" or "exactly" there. So the round 3 P2 on long delays is closed only without that word.
- **Failure cases** (clock 3:00 PM, run on `7e91329`):
  - "Remind me in about ninety minutes to call Bob at 8 PM." stores "in about ninety minutes to call Bob" for 8:00 PM. Without "about" it gets the fixed reply.
  - "Remind me in about one hundred twenty minutes to call Bob at 8 PM." does the same. This is the round 3 sentence with one natural word added.
  - "Set a reminder in about a few minutes to call Bob tomorrow at 9 AM." stores it for tomorrow.
  - "Remind me about the oven in about one hundred twenty minutes." goes to the model (`reminder_question` is True) instead of getting the fixed reply.
- **Scope:** these results are the same on `8df7c41`, so the fixes did not cause them. Digit counts the parser can store, such as "in about 90 minutes", work correctly.
- **Fix:** write `in\s+(?:` + `_APPROX_WORD` + `)?(?:` + `_DELAY_NUMBER` + `)` in both patterns, and add a row for each path.
- **Same cause, one more path:** "In about ninety minutes, remind me to call Bob." is not a reminder attempt, so it goes to the model, while "In ninety minutes, remind me …" gets the fixed reply. `_time_first_attempt` (line 976) should also skip these three words.

**[P3] Some topic sentences that start with "about" and a clock time are now refused** ([memory_rules.py:1013](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2b/src/tarsos/memory_rules.py:1013))
- "Remind me about one o'clock mass in 10 minutes." was stored on `8df7c41` and now gets the fixed reply.
- The refusal is safe and the contract does not name this sentence. No change needed.

**[P3] Other lead words still store the later time** (same pattern)
- "Remind me right at 8 PM to call Bob in 10 minutes." is stored for 3:10 PM. "at approximately 8", "sometime around 8 PM" and "just before 8 PM" behave the same way.
- These are outside the decided word list, unchanged from before, and the reply reads the stored time back.

**[P3] The round 3 decisions are not in the plan**
- The brief points to new sentences in section 1B, but `git diff 8df7c41 7e91329` changes no file under `docs/`.
- The "Two times" bullet (plan line 345) does not mention the lead words. Add one sentence with the fix.

**The three questions**
- **(a) Round 3 P2:** closed for the exact sentences and for spellings without "in about". The gap above remains. The Stop button test now checks the stop request and the stored turns.
- **(b) Regressions:** I compared 4,819 sentences on both commits.
  - The set results that changed all went from stored to refused, each with a leading time or delay plus a second time.
  - Some "about 2 hours … in one hundred twenty minutes" sentences changed from a model question to the fixed reply.
  - Cancel, read and answer results did not change.
- **(c) Cancel and read-back:** I found no new way to cancel without a yes, and no case where the reply names a different time from the one stored.

I ran the ten `tests/test_m5g5c2b_*.py` files one at a time and saw no failures. I did not run the full suite, mypy, ruff or `git diff --check`. The checkout stayed clean.

SIGN-OFF: REJECTED — a delay with "in about", "in around" or "in exactly" still bypasses the two-times refusal and the about/of fixed reply for long or unsupported counts.
