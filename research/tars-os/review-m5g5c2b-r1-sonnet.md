# M5-G5 C2b code review R1 (Sonnet)

Round 1 review of `dea4852`: one P2 blocks approval. A time followed by "tomorrow morning" or "tomorrow night" is now stored with the wrong task text.

**Findings**

**[P2] A day part after "tomorrow" ends up in the task text** (`src/tarsos/memory_rules.py:1157-1220`: `_TOM_HEAD_RE`, `_TOM_AT_HEAD_RE`, `_tomorrow_reminder`)
- **Cases**, with the clock at 26 Dec 2026, 3:00 PM (all run):

| Sentence | Stored task |
|---|---|
| "Remind me at 8 PM tomorrow night to call Bob" | "night to call Bob" |
| "Remind me at 8 AM tomorrow morning to call Bob" | "morning to call Bob" |
| "Set a reminder for 8 AM tomorrow morning to call Bob" | "morning to call Bob" |
| "Remind me at 9 PM tomorrow evening to take out the trash" | "evening to take out the trash" |
| "Remind me at 3 PM tomorrow afternoon, call Bob" | "afternoon, call Bob" |

- **Wrong result:** TARS says "I will remind you tomorrow at 8:00 PM: night to call Bob." and later speaks that text.
- **Contract:** 1B.3 says every other day word stays "not parsed". The first two sentences and the set form returned not parsed on base `23dfcd6`, so this is a regression.
- **Cause:** the head forms take everything after "tomorrow" as the task. `_has_day_word(task)` does not know a bare "night" or "morning".
- **Fix:** in `_tomorrow_reminder`, return None when the text right after "tomorrow" starts with morning, afternoon, evening or night. Add these sentences as rows.

**[P3] A second time phrase can become the task's opening** (`memory_rules.py:1153`, `_TOM_TAIL_RE`)
- "Remind me at 9 PM to call Bob at 8 AM tomorrow" stores "at 9 PM to call Bob" for tomorrow 8:00 AM. It was not parsed on base.
- The reply reads both times out, and the sentence is contrived.
- **Fix:** refuse when the captured task starts with "at TIME".

**[P3] Number words are missed in the "about / of" check** (`memory_rules.py:975-981`)
- "Remind me about the oven eight o'clock" and "... in ninety minutes" go to the model.
- 1B.3 wants the fixed "not parsed" reply, with numbers in digits or words. Nothing is stored either way.
- **Fix:** allow number words before "o'clock", and the larger number words in `_DELAY_SEARCH_RE`.

**[P3] Non-ASCII words are dropped before the yes check** (`src/tarsos/reminder_dialog.py:58`, `_OUTSIDE_WORDS`)
- `reminder_answer("не yes")` and `reminder_answer("yes 好")` both return "yes".
- This is a constructed case that needs non-Latin output from the recogniser.
- **Fix:** an answer containing letters outside a–z is no answer.

**What I checked**
- **Cancel without a yes:** I found no path to one. I read the core hold and clearing, the reducer's expiry and id naming, the gate rule and the guarded store write, including rows changed or added between question and yes. Negations and a bare "cancel" behave as the plan says.
- **Order, recording and read or write errors:** they match 1B.4 and 1B.1–1B.2 as far as I read them. Store work runs off the event loop.
- **Parser and cancel forms:** I ran about 80 set sentences, 30 cancel sentences and 30 answers against them.
- **Changed C1 tests:** the changes follow 1B.3 and 1B.4, and I found nothing weakened.
- **Tests:** the seven `test_m5g5c2b_*.py` files pass, run one at a time. I did not run the full suite, mypy or ruff.
- **Checkout:** unchanged.

SIGN-OFF: REJECTED — one P2: "tomorrow morning/night/evening/afternoon" after a time is stored as part of the task text, where the contract and the base code say not parsed
