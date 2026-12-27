# Character page code review R5 (Sonnet)

Code review of M5-G4 Character page, round 5 (`f2bd953..825bc1c`). I found no P0, P1 or P2.

**Findings**

**[P3] Pressing Save can drop "The rules could not be read." while it is still true** (`src/tarsos/static/shell/character_logic.js:561`, `trouble: null`)
- **Reason:** `loaded.rulesStale` stays true, so every rule line stays blank. A Save that starts no new read now removes the only words that explain why. Before this diff they stayed.
- **Case (reproduced):** save humor 60, get a 200, and let the follow-up read fail. The page says "Saved. The rules could not be read." Edit to 61, press Save and get a 422. The page says only "TARS refused these values. Nothing was saved." and all the rules are empty. The same applies to 429, 503 and "Nothing was different". The words and rules return only with a later read, such as going back to the tab.
- **Fix:** in `save()`, use `trouble: state.loaded.rulesStale ? line(WORDS.rulesUnread, "bad") : null`. A 200 that changed something starts a read, which already clears it.

**What I checked**

- **(a) Round 4 points are closed in every path I traced:**
  - Typing, slider, Defaults and Revert all change drafts through `setDrafts`. Otherwise only reads, save answers and Forget change them.
  - Both read paths compare every touched setting, and the lost-save path adds the sent ones.
  - Forget token twice keeps the "may or may not have been saved" words.
  - A new Save clears an old failed read.
- **(b) New rule:**
  - I found no send without Save, no read loop, no stuck Save, no silent overwrite and no warning about a change nobody made.
  - One behaviour is new and follows the work order. If you press Revert during a lost save and the save turns out to have been carried out, the page says "Saved." and keeps the old value in the field, marked "changed, not saved". Nothing is sent without Save.
- **(c) Tests are real checks:**
  - With `f2bd953`'s logic, the walk and the five new point 1–3 tests go red. The docs test also failed there, only because I left `docs/` out of that copy.
  - A mutant where a read overwrites the owner's value was caught by the walk and by many table rows.
  - The `call()` tests would catch a stalled 409 body that is not aborted, and a late 200 that changes the page. Their render count cannot see a duplicate dispatch, because the logic ignores it, so that would be harmless.
- **(d) Existing tests:**
  - All 256 table rows keep their six old expected values; only columns were added.
  - The walk's voice-change check now fires only when the draft differs from the saved value. Its separate "owner's text was overwritten" check still catches that case.
- **(e) Stop page:** none of its files are in the diff.

**Tests run:** the Character page file had 375 passed and the Stop page file 88 passed. I did not run the full suite, mypy, ruff or a browser. The checkout is unchanged; the experiments ran on copies in my scratchpad.

SIGN-OFF: APPROVED — the round 4 P2 and P3 points are closed, and only one P3 about the blank rules remains.
