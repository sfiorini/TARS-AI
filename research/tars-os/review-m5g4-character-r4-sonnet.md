# Character page code review R4 (Sonnet)

**Code review, M5-G4 Character page, round 4 (`ef6c60e..f2bd953`)**

I found no P0, P1 or P2. All the round 3 P2 findings are closed in the paths I traced, and so are the P3 points apart from the edges below.

**Findings**

**[P3] A leading-zero edit made before the press is still left out of the lost-save comparison** (`src/tarsos/static/shell/character_logic.js:399`)
- **Reason:** `pending.owner` holds only the sent settings and the edits made during the PATCH. An edit whose text differs from the saved value but means the same number is not sent, so it is missed.
- **Case (reproduced):** honesty is saved as 95 and the owner types `095`. They set humor to 60 and press Save. The answer is lost and voice sets honesty to 70. The page says "Saved." The next Save sends `honesty: 95` at the new revision and overwrites the voice change without a warning.
- **Why only P3:** it needs someone to type a leading zero.
- **Fix:** build the set from `[...state.edited, ...req.sent.keys(), ...req.owner]`.

**[P3] Pressing Forget token twice drops the uncertainty** (`character_logic.js:600`)
- **Reason:** the first press clears `request` and `pending`, so the second press sees nothing waiting.
- **Case (reproduced):** forget during a save, then press Forget token again. The message becomes "Token forgotten. The settings are no longer shown."
- **Fix:** keep `forgottenSaving` if the current outcome is already that text.

**[P3] The walk's new failed-read rule relies on the page's own state** (`tests/test_m5g4_character_page.py`, `const readWorked = … st.trouble === null`)
- **Reason:** if a working read failed to clear `trouble`, the rule would be skipped, which is the case it should catch.
- **Why only P3:** the all-pairs table still checks this with written-out messages.
- **Fix:** decide that a read worked from the delivered event, meaning a 200 with a valid body for the current request.

**What I checked**
- **(a) Round 3 points:**
  - Edits made during the PATCH now count when a lost save is resolved.
  - Every non-200 status is passed on as soon as the headers arrive.
  - A read that starts clears the old trouble.
  - A new token clears the refused-token words.
  - Repeated sentences are removed.
  - A 403 on a follow-up read keeps the words about what is still unread.
- **(b) Regressions:**
  - I found no new way to send without pressing Save, loop on reads, leave Save off while TARS answers, or show an unsaved value as saved.
  - An aborted or timed-out request cannot deliver a late event: its id no longer matches.
- **(c) Table and walk:** the table's 256 rows are literal expectations. The walk now takes a lost save from the delivered event. The one exception is the P3 above.
- **(d) Existing tests:** the changed expectations follow the work order. The "while reading" assertions are still exact matches, and `answered &&` is restored.
- **(e) Stop page:** none of its files are in the diff.
- **Tests run:** the Character page file had 365 passed, and the walk is within its 5 s limit. I also ran the Stop page file, which finished with no failures.
- **Not run:** the full suite, mypy, ruff, a browser or the mutation runs.
- **Checkout:** unchanged.

**Outside this diff, not counted:** a failed-read message from before a Save stays after a 422. The result reads "…Nothing was saved. The settings are not available now."

SIGN-OFF: APPROVED — the round 3 blockers are closed and only three narrow P3 edges remain.
