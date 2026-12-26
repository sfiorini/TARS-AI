# M5-G5 C1 code review R1 (Sonnet)

I reviewed `b4bbd92` against `d28c56b` and found two blocking (P2) problems, plus some minor ones. The four new C1 test files pass when run one at a time; I did not run the full suite.

In the paths below, `WT` is `/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan`.

## Blocking

**[P2] A compound delay without "and" sets the reminder too early.**
- **Where:** `WT/src/tarsos/memory_rules.py:954` (`_after_delay_or_time`), used at line 970.
- **Reason:** only a remainder starting with "and" is rejected. A second number and unit becomes the task text.
- **Failure, reproduced at 19:00:**
  - "Remind me in 1 hour 30 minutes to call Bob." is stored for 20:00 with the text "30 minutes to call Bob".
  - "…in one hour thirty minutes…" does the same. This one is new, because old code did not parse number words.
  - "in 1 minute 30 seconds" is stored 30 seconds early.
- **Effect:** plan §1.5 says such a delay is never turned into a shorter time. The reply does sound like a confirmation.
- **Fix:** return "not parsed" when the remainder starts with a count followed by seconds, minutes or hours, with or without a comma. Add rows for it.

**[P2] The deployment check for the clock cannot detect an unconfirmed clock.**
- **Where:** `WT/docs/deployment.md:1987` and `:2003`; code at `WT/src/tarsos/clock_line.py:120`.
- **Reason:** the warning is logged only when the check raises or times out. The real check, `clock_synced()`, turns every failure (no `timedatectl`, its own 2 s timeout, a "no" answer) into `False` without raising.
- **Failure:** the robot's clock is not synchronised after the install. The journal has no warning, so step 4 reads as healthy, but every reminder is refused. The sentence saying a "no" check logs the warning is false.
- **Fix:** log in `refresh()` whenever the state changes, including the first result, both confirmed and unconfirmed. Make step 4 look for the confirmed line.

## Non-blocking

**[P3] The clock can stay unconfirmed until restart.** `WT/src/tarsos/clock_line.py:107-120`
- If the default executor is full for more than 5 s, `wait_for` cancels the check before it starts. `run()` never runs, so `_busy` is never released.
- I reproduced this with a one-worker executor: still unconfirmed after the executor was free again.
- **Fix:** release the lock when the job is cancelled unstarted, or run the check on its own thread.

**[P3] A saved fact can be reported as not saved.** `WT/src/tarsos/memory_rules.py:1134`
- `store.index_row(...)` runs after the fact is committed and is outside any `try`. If it raises, the note says "not saved".
- Plan §1.2 forbids that. Move it inside the existing `try`. Row M02 only makes the enqueue and outbox steps fail.

**[P3] Some error texts keep the date line.** `WT/src/tarsos/llm.py`
- `strip_echo` covers only the non-200 HTTP body. It misses in-stream SSE error events, "malformed SSE data" errors and "response incomplete".
- A gateway that echoes the request in one of these would put the line in the turn's failure reason and the logs. §1.1 (3) asks for removal from error texts.

**[P3] The reminder branch uses untracked threads.** `WT/src/tarsos/core.py:3791` and `:3799`
- Both use `asyncio.to_thread`, not `_to_thread_tracked`. A shutdown can close the store under them, losing the write or the turn record.
- `_record_fixed_turn` also calls `history.record` from a worker thread, after `end_turn`. A session close in between can be followed by a late append.
- **Fix:** record history on the event loop before `end_turn`, and use the tracked helper for the store work.

**[P3] Other date words are kept as task text.** `WT/src/tarsos/memory_rules.py` (`_DAY_WORD_RE`)
- "Remind me at 8 PM on Fridays / next week / on January 3 / every day to …" is stored for today at 8 PM, with those words in the text.
- The reply states today's time, so the user can notice. "On Fridays" is arguably already covered by the plan's weekday rule; the others are outside its list.

**[P3] A comma hides the lead-in form.** "In 10 minutes, remind me to stretch." is not treated as a reminder attempt and goes to the model. Nothing false is stored.

**[P3] Some test coverage was lost.** `WT/tests/test_memory_rules.py`
- The removed assertions (owner entity, `local_only`, empty outbox) have no replacement for the new reminder path.
- I found no test of the speaker-mismatch veto on a fixed reminder turn. The code itself looks right.

## Checked with no finding
- **Date line:** stamped just before every POST, on a copy, for all three wire formats, including tool rounds, refusal retries and consolidation. Tool results are skipped, order and ids are unchanged, and the system part is untouched.
- **Echo removal in replies:** bracket text, split chunks, end of stream, and tone tags on and off lose and reorder nothing.
- **Echo in consolidation:** its reply is not stripped, but the grounding check rejected a proposed value containing the line.
- **Clock and shutdown:** requests and turns never wait for the check.
- **Reminder write:** the guard runs inside the transaction, and the replaced-turn cases follow the plan.
- **Openings:** the stop matcher, movement matcher, history and memory still get the original transcript.
- **Abilities text:** I found no contradiction with the rest of the prompt.
- **Changed tests:** apart from the lost coverage above, none is weaker.
- **Portability and docs:** I saw nothing that works only on macOS. I found nothing else wrong in `docs/limitations.md`.

SIGN-OFF: REJECTED — compound delays such as "1 hour 30 minutes" set a reminder at the wrong, earlier time, and the deployment step for checking the clock cannot detect an unconfirmed clock.
