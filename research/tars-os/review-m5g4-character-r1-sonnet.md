# M5-G4 Character page code review R1 (Sonnet)

Code review of `b94b058` (M5-G4 Character page, round 1). Both page test files exit 0 under node, so none of the problems below is caught by a test. I changed nothing in the checkout.

All paths are under `/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/static/shell/`.

**[P2] A field moved back while Save is running is overwritten** (`character_logic.js:153`)
- **Reason:** `mergeDrafts` treats a field as touched only if its text differs from the old saved value.
- **Case (reproduced in node):** humor is saved at 40. Set 60, press Save, then drag back to 40 before the answer arrives. The answer puts the field at 60 and says "Saved.", with nothing marked as changed. The owner's last input is gone.
- **Contract:** row 15 says the moved value stays and counts as changed. The test only moves a setting that was not sent.
- **Fix:** on a save answer, compare each sent field's draft with the value that was sent. Keep it if it differs. Alternatively, record which names were edited while the request was waiting. Add this case as a test.

**[P2] A read on returning to the page keeps a message that is no longer true** (`character_logic.js:252`)
- **Reason:** `applyRead` clears the message only when `followUp === null`, and the visibility read uses `"background"`.
- **Case (reproduced):** Save gets a 409 and the re-read fails. The owner leaves the tab and comes back, and the read works. Save is now enabled, but the page still says "The new values could not be read: Save stays off until they can."
- **Other cases:** "No answer from TARS. The settings were not read." stays above freshly loaded settings. "Saved." stays above a value that voice has since changed (reproduced: saved 60, now shows 10).
- **Fix:** a successful background read should clear or replace read-failure and conflict-unread messages, and "Saved.". Keep the "I do not know whether it was saved" outcome only where it is still wanted.

**[P2] A focused number field keeps a stale value after a read** (`character.js:123`)
- **Reason:** `updateRow` never rewrites the focused number input, even when the logic has moved its draft to a new saved value.
- **Case (from the code, not run in a browser):** tap the humor number field (40) without editing it, lock the phone, say "set humor to 10", then unlock. Focus stays on the field, so it shows 40 while the slider and "Saved: 10" show 10. It is not marked changed and Save is off. The page shows 40 as if it were the current value.
- **Fix:** skip the rewrite only when the draft has not changed since the last render (the owner is typing). If the draft changed because of a read or save, write it even when the field is focused. For example, remember `el.lastText` and write when `row.text !== el.lastText && el.number.value !== row.text`.

**[P3] Smaller points**
- `character_logic.js:267`: with `durable: false` followed by a failed rules re-read, the message becomes "Saved. The rules now in force could not be read." and the restart warning is lost. Keep the warning.
- `character_logic.js`, `settleRead`: a 403 on the re-read after a 409 does not set `blocked`, so Save is enabled with the old revision (reproduced). The server answers 409 again, so nothing is overwritten. Set `blocked` for any failed conflict re-read.
- `character_logic.js`, `settleSave`: a 429 (10 failed auth attempts in 60 s) reads as "I do not know whether it was saved", although nothing was saved.
- `character.js:31`: `memoryToken` is used whenever `sessionStorage` is empty. A page restored from the back/forward cache could keep using a token forgotten on another page. `no-store` makes this unlikely. Use the fallback only when storage throws.
- `shell.css:216`: `html { scroll-padding-bottom }` also applies to the Stop and home pages, with a 9rem fallback. `button:disabled` is global too, though I found no disabled buttons on the Stop page. Scope the padding to the Character page.
- `character.js:83`: every number field is named "Number, 0 to 100"; only the fieldset legend says which setting it is. Label it with the legend, as the slider is.
- `character.js`: Save and Revert disable themselves when pressed, so keyboard focus is likely to drop to the page body.

**What I checked**
- The outcome table against the logic, including late and lost answers, Forget token or a new token during a save, edits during a read, and hide and show. Request ids correctly ignore late answers.
- Only Save sends a PATCH, carrying only the changed settings and the loaded revision.
- Server text goes through `textContent`. CSP and headers match the Stop page, and the persona API is unchanged.
- Server answer shapes against `persona_api.py`.
- Shared CSS and routes: the only effects on other pages I found are the intended 44 px targets and the CSS point above.
- No unrequested feature beyond the in-memory token fallback.
- I did no browser run of my own, and I did not run the full suite, mypy or ruff.

SIGN-OFF: REJECTED — three P2 defects: an edit made during Save is overwritten, stale or false messages survive a background read, and a focused number field shows an outdated value
