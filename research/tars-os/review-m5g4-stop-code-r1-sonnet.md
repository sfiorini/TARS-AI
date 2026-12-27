# M5-G4 Stop page code review R1 (Sonnet)

**Review result for 944435e: one blocking finding (P2) and five P3s.**

**[P2] `src/tarsos/static/shell/live.js:103`: a Stop tap is lost without a word if another finger is already on the screen.**
- **Reason:** `!event.isPrimary` drops every touch that is not the first one down, and browsers send no click for a second touch either.
- **Failure case:** the thumb of the holding hand rests on the screen edge and the owner taps STOP. I reproduced this in headless Chrome with two touch points: 0 requests, and the words stayed "Ready. Press Stop if TARS moves." The fix brief says "primary button or touch".
- **Fix:** filter only on `event.button !== 0`, and set the mark only for a primary pointer (`if (event.isPrimary) pointerPress = true;`), because a second touch gets no click to clear it.
- **Test:** `tests/test_m5g4_stop_page.py:721-729` currently requires the dropped touch, so change that row to expect one send. A secondary mouse or pen button stays ignored.

**[P3] `src/tarsos/static/shell/stop.js:686-695`: a late answer is shown as fresh.**
- **Reason:** the 5 s limit is enforced only by `tick`, and `answered()` stamps the line with the arrival time.
- **Failure case:** the laptop sleeps or the tab freezes right after a press, and on wake the buffered response runs before the interval. An hour-old "Stopped." then shows with no age. This is from reading the code; I did not reproduce it.
- **Fix:** if `event.now - state.pending[id] >= REQUEST_TIMEOUT_MS`, show NOT CONFIRMED. Count the age from the press time.

**[P3] `live.html:18` (the empty `#answer`) and `shell_api.py:45`: the button can be dead and silent.**
- **Failure case:** the HTML loads but `live.js` or `stop.js` does not, for example when the tunnel drops in between. The assets also have no `Cache-Control`, so after a redeploy a cached old `stop.js` could meet a new `live.js`, and the module would fail on a missing export. In both cases STOP does nothing and no words appear.
- **Fix:** put "Stop is not working on this page: reload. If TARS moves, switch it off." in `#answer` in the HTML, so `render()` replaces it. Serve the assets with `no-cache`.

**[P3] `stop.js:661-663`: "Use token" replaces a live or bad answer with "Ready."**
- **Failure case:** Enter in the token field during a pending press, or after "NOT CONFIRMED: switch TARS off.", shows "Ready. Press Stop if TARS moves."
- **Fix:** keep the line while a request is pending or the last answer is bad; only set `hasToken`.

**[P3] `docs/deployment.md`, the "Pressing **Stop** sends one…" paragraph: one sentence is wrong.**
- **Reason:** it says `NOT CONFIRMED: switch TARS off.` is shown for a refused token. The page actually shows "NOT SENT: the token was refused…".
- **Fix:** give the refused token its own sentence. It would also help to tell the owner to press Stop once before a movement test, since "Ready" does not check the token and "Nothing was moving." does.

**[P3] `live.js:81`: a token with a character that cannot go in a header is reported as a network fault.**
- **Failure case:** a pasted zero-width space survives `trim()`, `fetch` throws, and every press says "NOT CONFIRMED… (network error)" while the bad token stays stored. The direction is safe, but the reason sends the owner to check the tunnel.
- **Fix:** reject anything outside printable ASCII before storing or sending, and say the token has a bad character.

**What I checked**
- **Tests:** `test_m5g4_stop_page.py` 51 passed, `test_memory_api.py` 142 passed, `test_m5g3b2a_web_stop.py` 12 passed. No existing test was weakened.
- **Other presses, in headless Chrome:**
  - A single tap sent once, and so did a long press.
  - A slide-off got `pointercancel`, and the next click without a pointer still sent.
  - I found no realistic way for the ignore mark to get stuck.
  - I checked held keys by reading the code and its tests.
- **Visibility:** at 320x568 and 375x667, the "no token" and 401 words stayed on screen after the token field took focus.
- **Assets route:** HTML in any letter case and encoded traversal attempts returned 404.
- **Token and lockout:** the token stays out of URLs and `localStorage`. The server locks out after 10 failures in 60 s per client address, shared by all tabs through the tunnel. The page forgets a token after a 401. A 403 keeps the token, so 10 presses at the wrong address would also lock out the correct tab for up to 60 s. I did not count this as a finding.
- **Other:** pages have the CSP and `no-store`, use no inline code and put text only through `textContent`. Read-only shell answers show as HTTP 503. Memory and Studio use the shared key. The rsync excludes do not drop `static/shell`.

I changed nothing in the checkout, and used only a fake server on localhost.

SIGN-OFF: REJECTED — a Stop tap made while another finger touches the screen is silently dropped (`live.js:103`).
