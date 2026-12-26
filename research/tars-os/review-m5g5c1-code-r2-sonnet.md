# M5-G5 C1 code review R2 (Sonnet)

I reviewed the fixes in `3f604c0` against `b4bbd92` and found two blocking (P2) problems, both in reminder parsing. The other round 1 P0–P2 findings look resolved.

The four `test_m5g5c1_*` files pass, run one at a time. I did not rerun the full suite, mypy or ruff, and I did not replay each new test against the old code. The reproductions below call `parse_remind` and `reminder_attempt` directly, with now = 2026-12-26 19:00. The checkout is unchanged.

## Blocking

**[P2] A comma after a bare number still sets the reminder too early.**
- **Where:** `src/tarsos/memory_rules.py:844` (`_BARE_COUNT_REST_RE`).
- **Reason:** only `\s+to` or end of text may follow the number. A comma, which speech-to-text can easily add, gets past the check.
- **Failure:** "Remind me in 1 hour 30, to call Bob" is stored 3600 s ahead with the text "30, to call Bob". It should be "not parsed". The same pattern lets "one hour thirty, to …" through.
- **Fix:** accept punctuation before "to" or the end, for example `(?:\s*,?\s*to\b|\s*,?\s*$)`, and add the comma rows.

**[P2] Compound delays in the time-first form are not treated as reminder attempts.**
- **Where:** `src/tarsos/memory_rules.py:849-856` (`_ATTEMPT_RE`).
- **Reason:** the detector allows one count and unit, or one extra bare number, before "remind". A second unit or "and …" breaks the match. This leaves fix list 1, points 1 and 2 incomplete ("malformed ones still get the fixed reply").
- **Failure:** `reminder_attempt` is False for all of these, so they go to the model instead of getting the fixed "I did not get the time" reply:
  - "In 1 hour 30 minutes remind me to call Bob."
  - "In one hour thirty minutes, remind me to call Bob."
  - "In an hour and a half remind me to call Bob."
  - "In 1 hour and 30 minutes, remind me to call Bob."
  - "In 2 minutes 30 seconds remind me to flip it."
- **Effect:** nothing is stored, but plan §1.3 says a reminder attempt never reaches the model. "In 1 hour 30 remind me" is already handled correctly, so the two forms disagree.
- **Fix:** let the lead-in detector accept further parts (`and a half`, `and N units`, `N units`, with optional commas) before "remind", and add rows.

## Non-blocking

- **[P3] `memory_rules.py:841`:** `a second` and `2 minute` count as a second delay. "Remind me in 10 minutes a second coat is due" and "… 2 minute noodles are ready" used to be stored and are now refused. The refusal is spoken, so nothing wrong is stored.
- **[P3] `memory_rules.py:824`:** "Remind me to ask Bob if he works at night at 8 PM" stores "ask Bob if he works". This follows the "directly beside the time" rule, but it silently cuts the task.

## What I checked

- **Clock thread:** at most one check thread is alive. A hang does not block exit, the clock recovers when the hung check ends, and a late answer is ignored. I found no fault.
- **Outgoing copy:** signed and unknown blocks are left untouched, and tool-call arguments and results are still cleaned. I found no fault in tool replay.
- **Shutdown:** the live-turn check now fails once shutdown starts, and the reminder write and turn record run on tracked workers.
- **History and `end_turn`:** history is recorded on the event loop before `end_turn`. A slow memory write delays `end_turn`, as it does for model turns. Memory failures are caught, so `end_turn` is still sent.
- **Search-free requests:** the retry and tool-free rounds keep messages one for one, with tool results preserved, and do not say search is available.
- **Also:** error-text cleaning, consolidation filtering, the remember note, the abilities text, the L68 wording and the deployment clock step showed no blocking problem.

SIGN-OFF: REJECTED — "1 hour 30, to …" still stores a reminder 30 minutes early, and time-first compound delays still reach the model instead of getting the fixed reply.
