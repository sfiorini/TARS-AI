# M5-G4 Stop page code review R2 (Sonnet)

I found no blocking problems in b9c9664 and nothing I'd report as a finding, at any level (P0 to P3).

**(a) Round 1 points**
- Every point in both reports and all ten on the fix list are closed, including the round 3 wording rule for Use token.
- At b9c9664, `tests/test_m5g4_stop_page.py` passes (73 tests).
- With the new tests run against the 944435e `src` and `docs`, 24 fail. They include a test for each round 1 point.
- Studio, Memory (`memory_page.py:414`) and Live each remove both old keys on load.

**(b) Ways to press and answers**
I drove the real page in headless Chromium (1243) with CDP input against a fake localhost server.

| Input | Requests sent |
|---|---|
| Mouse, mouse with Shift held, tap, pen | 1 each |
| Enter, Space, script click | 1 each |
| Second finger while another is elsewhere, then a script click | 1, then 1 |
| Two fingers on the button | 2 |
| Slide off, or release outside the window | 1; the next key or mouse press also sent 1 |
| Right button | 0 |

A 401 showed the refused words and removed the stored token. Use token then showed the new ready words and stored the replacement. None of the answer changes broke a normal answer path.

**(c) Lost presses and wrong or old answers**
- **Late results:** answers and failures at 5 s or more show NOT CONFIRMED. The age counts from the press.
- **Superseded results:** only the newest press can set the words. A press that sends nothing (no token, or a bad one) says NOT SENT and supersedes an older waiting answer, so the old answer is not shown as the new one.
- **Tokens:** a late 401 removes only the token that request used. A replacement stays.
- **Dead page:** the words are in the HTML until the script replaces them. Assets are sent with `no-cache`.

**Not checked**
- **Other browsers:** I did not test Firefox or Safari. The click de-duplication at `src/tarsos/static/shell/live.js:179` relies on keyboard and assistive clicks having `pointerId` -1, which I confirmed only in Chromium.
- **Older browsers:** where a click has no `pointerId`, a leftover pointer mark could swallow a click only if that click had no `pointerdown` and `detail` above 0. I know of no real input that does this.
- **Other tests and tools:** I did not run the other test files, mypy or ruff.
- **Robot:** nothing was checked on it.

I changed nothing in the checkout.

SIGN-OFF: APPROVED — all round 1 points are closed with tests that fail on the old code, and I found no lost press or wrongly believed answer.
