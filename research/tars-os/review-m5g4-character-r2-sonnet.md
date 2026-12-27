# Character page code review R2 (Sonnet)

Code review of M5-G4 round 2, `b94b058..d3d241f`: two P2 findings, so I reject it. All paths are relative to the `wt-c2a` checkout. I reproduced each case below by running a copy of `character_logic.js` in node, outside the checkout.

**[P2] A save with no answer, then a failed re-read, loses what was sent** (`src/tarsos/static/shell/character_logic.js:271-285`, `297-298`)
- **Reason:** `sent` lives only on the immediate follow-up read. If that read fails, any later read is a plain background read and compares against the pre-save values.
- **Case:** humor is 40. Set 60 and press Save. The network drops, so both the answer and the re-read are lost. You come back to the tab and the read succeeds.
  - **The save was applied:** the page says "Somebody changed the settings meanwhile (by voice or in another window)." It was your own save, and nobody else changed anything.
  - **The save was not applied:** the message is blank, not "It was not saved."
- **Why it matters:** this breaks point 4 of the work order and shows a false statement. A dropped network losing both requests is a very plausible case.
- **Fix:** keep the unconfirmed `sent` map in state until a read succeeds (cleared on forget or a new save), and apply the no-answer wording to whichever read succeeds first. Add tests for both outcomes.

**[P2] After a lost save, a voice change to the sent setting gets no conflict message** (`character_logic.js:276`, with `skipVoice` at `:163`)
- **Reason:** every sent name is excluded from voice detection, whatever value the read finds.
- **Case:** humor is 40. Send 60, the answer is lost, and voice sets 45. The re-read shows only "It was not saved.", with the field at 60, "Saved: 45" and Save on. The next press sends 60 with the new revision and overwrites 45.
  - The message can also be false: the 60 may have been applied before voice changed it.
- **Why it matters:** this breaks point 2 ("whatever started the read"). It also breaks the walk invariant in the work order: never overwrite a voice change without that message.
- **The walk hides it:** `tests/test_m5g4_character_page.py:1238` skips exactly this case.
- **Fix:** skip voice detection only when the read value equals the sent value or the old value. Any third value gets the conflict message. Narrow the exclusion in the walk to match.

**[P3] An edit moved back during a save that then fails stays as a hidden edit** (`character_logic.js:404-405`)
- **Case:** send 60, drag back to 40 while waiting, and get a 503. The row looks clean. Voice later sets 45, and the page shows 40 as "changed, not saved" with the conflict message and Save on.
- **Why only P3:** it is not silent, and the case is narrow.
- **Fix:** when a save settles without success, drop names from `edited` whose draft equals the saved value.

**[P3] A successful background read clears messages that are still true** (`character_logic.js:285`)
- **Case 1:** Save is waiting, you switch tabs and back, and the answer is 503, 422 or "Nothing was different." The queued read (`:374`) erases that outcome as soon as it succeeds.
- **Case 2:** any tab return also removes "In use now, but it may not survive a restart." and the 403 address hint.
- **What is safe:** nothing is shown as saved, and the fields stay marked as changed.
- **Fix:** on a background read, clear only read-failure words, conflict-unread words and a "Saved." whose value moved.

**What I checked**
- **Round 1 findings:** these are closed in the paths I traced:
  - edits made during a successful save;
  - the focused number field;
  - a 409 followed by 401, 403 or a failed read;
  - 429 wording;
  - stale rules after a failed rules read;
  - one queued read on tab return, with no read loop;
  - reading the stored token first;
  - number field names, focus after Save and Revert, and CSS scoping.
- **Still open:** points 2 and 4 are not closed in every path (the two P2s).
- **Existing tests:** the two changed expectations follow the new decisions. The `toUpperCase` check is narrowed to the one helper, which is acceptable.
- **Random walk:** the invariants are mostly sound and the reach thresholds are meaningful, apart from the exclusion above. It also never checks that a message is true, so it misses the first P2. I did not repeat the implementer's mutation runs.
- **Stop page:** its HTML and JS are untouched in this diff, and the CSS changes only narrow selectors to the Character page.
- **Tests run:** the Character and Stop page files gave 163 passed with 1 warning. I did not run the full suite, mypy, ruff or a browser.
- **Checkout:** unchanged.

SIGN-OFF: REJECTED — a lost save followed by a failed re-read gives false or missing outcome words, and a voice change to a sent setting after a lost save can be overwritten without the conflict message
