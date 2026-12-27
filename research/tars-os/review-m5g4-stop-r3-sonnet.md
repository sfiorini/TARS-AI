# M5-G4 Stop page code review R3 (Sonnet)

**Code review, M5-G4 Stop page, round 3 (`b9c9664..4655f37`)**

**Findings**

[P3] [docs/deployment.md:1164](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/docs/deployment.md:1164): the new sentence "White space inside a token gives the same sentence" is wrong for an ordinary space.
- **Reason:** `HEADER_SAFE` (`stop.js:61`) accepts `\x20`. Only other white space, such as a no-break space or a tab, gives the bad-character words.
- **Failure case:** I ran the real `live.js` under node with `tok 123`. **Use token** stored it and showed "Ready.", and **Stop** sent a request. A real server would answer 401, so the page would say the token was refused, not that it has a bad character.
- **Why P3:** nothing is lost silently or wrongly believed. It is a user-doc sentence, not a line of the locked contract.
- **Fix:** "A no-break space or other non-ASCII space inside a token gives the same sentence; an ordinary space is sent as typed, and TARS refuses the token if it does not match."

**(a) The round 2 points**
- **Backward clock step:** closed. All times in `live.js` come from `pageNow()`. End to end with faked clocks:

  | Case | Words shown |
  |---|---|
  | Clock set back 10 s, answer after 5.2 s | NOT CONFIRMED |
  | Sleep: monotonic clock stands still, date moves 5.2 s | NOT CONFIRMED |
  | Normal answer after 0.3 s | Stopped. |
  | Clock set back 10 s, answer after 0.3 s | Stopped. |

- **Trimming:** closed by the written decision, which is safe. Removing white space at the ends only changes what was pasted around the token. The same function serves both **Use token** and **Stop**.
- **Click without `pointerId`:** left as it is by decision. It was P3 and I found no new input that reaches it.

**(b) Ways to press and answers**
The click, pointer, key and reducer paths are unchanged apart from where the time comes from. I found nothing broken.

**(c) Lost presses and wrong or old answers**
I found no new way. The clock only moves forward. If the date jumps ahead, an answer can read NOT CONFIRMED when it wasn't late, which errs on the safe side. Rounding between the two clocks can only inflate ages very slightly.

**Tests**
- `tests/test_m5g4_stop_page.py`: 81 passed at 4655f37.
- With the `b9c9664` versions of `live.js`, `stop.js` and `deployment.md`, 6 of the new tests fail, including the clock regressions. The two space behaviour tests pass there, as expected for a decision that changes no behaviour.
- `git diff --check` is clean and the checkout is unchanged.

**Not checked:** real browsers (this round used node only), the other test files, mypy, ruff and the robot.

SIGN-OFF: APPROVED — both round 2 P2s are closed (the clock by a tested fix, the trimming by a safe written decision) and I found no lost press or wrongly believed answer; one P3 doc sentence remains.
