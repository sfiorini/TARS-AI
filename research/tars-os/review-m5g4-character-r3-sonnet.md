# Character page code review R3 (Sonnet)

**Code review, M5-G4 Character page, round 3 (`d3d241f..ef6c60e`)**

The round 2 data-safety findings are closed. Two problems remain in the new two-message model, both reproduced by running the old and new logic side by side.

**[P2] "The token was refused." stays after a new token has been accepted** ([character_logic.js:464](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/static/shell/character_logic.js:464), outcome set at line 413)
- **Reason:** a 401 on Save puts the refusal in `outcome`. A read that works clears only `trouble`, and `useToken` clears only the "Token forgotten" words.
- **Case:** Save gets a 401, the owner pastes a good token and presses Enter, and the read succeeds. The settings show, and the message still says "The token was refused." in the bad tone. It reads as if the new token was refused. At `d3d241f` the message was empty here.
- **Fix:** in `useToken`, also clear an outcome equal to `WORDS.refused`, and clear a stale token `trouble`. Add a test for Save 401, new token, successful read.

**[P2] The same sentence appears twice** ([character_logic.js:266](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/static/shell/character_logic.js:266))
- **Reason:** outcome and trouble are joined with no check for repeats. The work order says "No sentence may appear twice".
- **Cases:**
  - Save 503, then a tab return with a read 503: "The settings are not available now. Nothing was saved. The settings are not available now."
  - Save 429, then a read 429: "Too many wrong tokens; wait a minute." appears twice.
  - Save 401, then a second bad token: "The token was refused. The token was refused."
- **Fix:** when the outcome already holds the trouble's lead sentence, show it once, for example "… Nothing was saved. The settings were not read." Add the three cases as tests, and a no-repeated-sentence rule to the walk.

**[P3] "Enter the session token first." stays while the entered token is being read** (`character_logic.js:464-472`)
- **Case:** open the page with no token, paste one and press Enter. Until the answer arrives, up to 10 s, the page still asks for the token. It used to say "Reading the settings...". The old "refused" trouble lingers the same way.
- **Fix:** clear `trouble` when `useToken` starts a read.

**[P3] Forget token during a lost save drops the uncertainty** (`character_logic.js:565-577`)
- **Case:** the save gets no answer, its read fails, and the owner presses Forget token. The page says only "Token forgotten. The settings are no longer shown."
- **Fix:** use the "may or may not have been saved" form when `state.pending !== null` too.

**[P3] The walk is weaker in two places**
- [test_m5g4_character_page.py:1263](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/tests/test_m5g4_character_page.py:1263) now excuses a vanished edit on any 200 response, including a stale or doubled one. Before, it had to answer the current request. Restore `answered &&`.
- At line 1288, the walk learns that a save was lost from the page's own `st.pending`. A path that failed to set it would not be flagged there. Derive it from the delivered event instead: a network failure, timeout, unreadable 200 or unexpected status on a save.

**What I checked**
- **Round 2 findings:** these are closed in the paths I traced:
  - a lost save followed by failed reads;
  - a voice change after a lost save;
  - an edit moved back during a failing save;
  - background reads keeping the outcome;
  - the restart warning after a 401;
  - a 409 with an unreadable body.
- **New model:** I found no path that sends without a press of Save, loops on reads, leaves Save stuck off with a working server, loses unsaved values, or shows an unsaved value as saved.
- **Random walk:** the resolution table takes its values and revision from the simulated server's answer. The "carried out" check is independent of the page. The base values and base revision come from the page's loaded state, which is reasonable.
- **Existing tests:** the changed message expectations follow the new decisions. The only loosening I found that matters is the one above.
- **Stop page:** none of its files are in the diff.
- **Tests run:** the Character page file had 98 passed and the Stop page file 88 passed. I did not run the full suite, mypy, ruff, a browser or the mutation runs.
- **Checkout:** unchanged.

SIGN-OFF: REJECTED — a stale "The token was refused." stays after a new token works, and outcome plus trouble can repeat the same sentence.
