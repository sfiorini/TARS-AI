# M5-G5 C3a code review R1 (Sonnet)

Round 1 review of `abc1cc9`: rejected, with one P1 and two P2.

**[P1] The running summary is cut in the middle of an entry** (`src/tarsos/recall.py:1183-1196`; skip check at `:1146`)
- **Cause:** the old truncation branch still does `collapsed[:text_room] + "…"` on the whole summary string. 3A.2 says it is cut at its end only, by the entry rule (shortened inside its quotes, or left out). A turn may be skipped only if the line as shown holds it, but `summary_shown` is the text before the cut.
- **Case:** the store holds a full core profile and three older episodes about the plumber. The session summary ends with `User: "The plumber comes on Friday to fix the leaking kitchen tap"`. The question is "plumber".
- **Result:** the line ends `… | User: "I also want to paint the fence a very dark green colour before winter comes" | Us…`. The label is broken and the plumber entry, the one asked for, is gone. It does not appear as a turn line either.
- **Likelihood:** episode lines can now be up to 600 characters each, so this can easily happen on the robot. With TARS entries, the cut can also leave `TARS: "…` without its closing quote.
- **Fix:** cut the summary entry by entry with `entry_for`, drop an empty rest, and pass the text as actually shown to `_summary_holds_turn`. Add a row for the shown line in a small room.

**[P2] Recall time now grows with every turn of every candidate episode** (`src/tarsos/recall.py:751-775`, called at `:1018`)
- **Cause:** every turn of every candidate episode is cleaned, tokenised and fuzzy-matched against every question word before anything is chosen. Only a few episodes ever fit the block.
- **Measured on the laptop**, 30 episodes of random 20-word turns, short query and long query:

| Turns per episode | This commit | Base `795c54e` |
|---|---|---|
| 10 | 2 / 6 ms | 0.3 ms |
| 30 | 6 / 16 ms | 0.3 ms |
| 100 | 21 / 57 ms | 0.3 ms |

- **Profile:** `_same_word` and `_token_matches` account for most of the time (about 1.2 million calls each).
- **Effect on the Pi:** it is several times slower than the laptop, though I did not measure it. The 50 ms p99 limit is at risk at about 30 turns per episode. A chunk may hold 100 turns, and cheap non-statement turns make large chunks likely.
- **Fix:** build entries only when the tier loop reaches an episode, and stop once no room is left. Also cache the match result per distinct word. Add an episode with many turns to the benchmark.

**[P2] The "20 turns in one episode" row cannot fail** (`tests/test_m5g5c3a_outcomes.py:540-544`)
- **First reason:** all 20 entries fit in the episode line, so nothing has to be chosen.
- **Second reason:** the matching turn also appears as its own `- [turns:20]` line, so `"tomato" in block` passes even if the episode drops it. I printed the block and both are there.
- **Fix:** use entries long enough that not all fit, and assert on the `[episodes:N]` line only.

**[P3] Smaller points**
- **Second query ranking** (`recall.py:944-958`): episode hits and TARS-turn hits are joined into one list. A requested TARS turn can therefore start at rank 25, behind ordinary turns and facts. Add each kind with its own `add` call.
- **Summary skip probe** (`recall.py:883`): it compares only the first 20 characters of text. A dropped turn that starts like a shown one is skipped too.
- **Summary length row** (`tests/test_m5g5c3a_outcomes.py:555`): `body = 100 + over % 60` gives only 60 distinct inputs, not every length from 1 to 400 over. It also checks only the stored summary, not the shown line, which is how the P1 got through.
- **Switch log row:** only the pure function is tested, not start-up.
- **For information, not a code defect:** "I like your jokes", "I like my job", "I like how you talk" and "I like nothing" are stored as likes. The locked word list in 3A.1 allows them.

**What I checked**
- **Read:** the source diff, the outcome and property tests, the docs and script changes, and the changes to existing tests in part.
- **Ran:** the two new test files (110 passed) and throwaway probes of the statement forms, the asks test, episode room, the summary cut and timing.
- **No other blocker found in:**
  - blocked turns on both paths
  - the "remember" order
  - single-value replacement across turns
  - labelling of turns and episodes, and quote escaping
  - the proposer removal
  - existing stores (no migration, no rewrite of turns or facts; only the old-form summary is rebuilt, as planned)
- **Not run:** the full suite, mypy, ruff and the real-model benchmark.

SIGN-OFF: REJECTED — the running summary is still cut mid-entry at recall, which breaks 3A.2 and loses matched turns; per-turn episode matching also puts the Pi recall limit at risk, and one outcome row cannot fail.
