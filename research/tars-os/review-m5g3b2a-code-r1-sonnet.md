# M5-G3b part 2a code review R1 (Sonnet)

Review of 51d2a56 against 7d031d8, round 1. I found no P0 to P2 issues. There are five P3s.

**P3-1: the outcome table is checked less than it claims** (`tests/m5g3b2a_outcome_rig.py`, `_check` and `cancels()`)
- "Session ended: yes" and "n/a" are never asserted. Only "asked" and "no" are, and "no" only checks that core did not ask.
- "History and memory: normal" is never asserted, and memory is not checked in any row.
- "Voice request cancelled: yes" counts `voice_release` as well as `abort`. In R10 and R11 (and R7), the release after the movement ends can satisfy the cell even if nothing was cancelled.
- Failure case: a change that stops writing history for a normal turn, or that removes a button cancel where a release follows anyway, can leave the row green.
- The owner's session-end rule has its own tests (`test_m5g3b2a_session_end.py`).
- Fix: assert the owner's session state for "yes" and history length for "normal", and count aborts and releases separately.

**P3-2: a press during ATTENDING bars the previous turn** (`src/tarsos/core.py`, `stop_by_button`)
- `turn_id` only advances when AudioReady moves ATTENDING to LISTENING.
- Failure case: wake, press Stop while the acknowledgement plays, then say a movement name. That utterance is turn N+1, so it is not barred and the movement starts.
- The words come after the press, so this is defensible, but OPEN-4 says the bar covers the turn current at the press.
- Fix: in ATTENDING, bar `turn_id + 1`, or record in the table that such a command counts as new.

**P3-3: two sentences in the docs say too much** (`docs/deployment.md`, the new `/api/stop` row and voice request paragraph)
- "No other command delays the owner's answer to a stop" is not true. The settle still takes the owner lock, which staging can hold during a blocked I2C read. The answer is then `unconfirmed` after 1.0 s. The fence itself is not delayed.
- "`no owner` when no owner answers the first connection" should say the socket is missing or refuses the connection. An owner that accepts and stays silent gives `unconfirmed`.

**P3-4: repeated stops can queue** (`src/tarsos/core.py`, `_stop_executor`, 4 workers)
- Failure case: the owner hangs and Stop is pressed five times within 1.5 s. The fifth send waits for a free worker, up to 1.5 s, and longer with more presses.
- The earlier requests are already on the socket, so I see no lost stop.
- Fix: use one daemon thread per stop, or let presses share an outstanding request of the same kind.

**P3-5: a gate resumption keeps the earlier match** (`src/tarsos/core.py`, `_stop_records` is keyed by turn)
- Failure case: attempt 1 transcribes "stop", the speaker carries on, and attempt 2 transcribes without it. The admitted turn still gets the stop reply or starts no movement.
- This errs towards standing still and the code comment says it is intended. No table row or contract line covers it, so it is worth adding one.

**What I checked**
- **Movement after a stop:** the bar or stop-match gate holds at lookup, owner status, request, execute, the poll loop, acceptance and start. A request in transit is refused by `issued_at_monotonic` or aborted, and an abort waits for any outstanding stop. I found no path that starts a movement in a matched or barred turn, including when the stop never reached the owner.
- **Lost or delayed stops:** the send is made synchronously from the effect on its own pool, a cancelled or replaced turn does not cancel it, and the owner runs the fence before any worker. Closing core waits for outstanding stops.
- **Truth of replies:** the reply function matches the table's cells. Both `no owner` clarifications are implemented, and an older stop's answer cannot clear a later loss of sight.
- **Matcher and effect:** the word lists and own-limb rule follow the contract's wording. `StopMotion` is emitted before admission, and stale or duplicate transcripts are dropped.
- **Web:** `/api/stop` shares `/api/tap`'s auth check and failure count and runs on the event loop.
- **Other changes:** `voice_play` has one sender and it sends `issued_at_monotonic`. The `_disarm` wording change and the harness switch-off look right. I saw no weakened existing test.
- **Tests run:** I ran the 14 `test_m5g3b2a_*` files one at a time and saw no failures. I did not run the full suite. The checkout is unchanged at 51d2a56.

SIGN-OFF: APPROVED — no P0-P2 found in stop delivery, movement barring or reply truth; five P3 notes on test strength, docs and edge cases
