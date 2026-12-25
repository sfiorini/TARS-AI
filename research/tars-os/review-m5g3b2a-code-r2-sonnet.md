# M5-G3b part 2a code review R2 (Sonnet)

No P0 to P2 findings. All the round 1 findings are closed in the product code, and I have four P3s.

**Findings**

`[P3]` `tests/test_m5g3b2a_settle_pair.py:64`: neither new settle test catches the removed lock coming back.
- **Evidence:** with `_stop_settle_lock` put back, both tests pass. Both also pass against the unfixed `src` of 51d2a56. So the point 3 test was not red before the fix, although the fix notes asked for that.
- **What is guarded:** the ticket predicate. With the old pending-disarm condition restored and the lock still removed, both fail (187 of 200 pairs wrong).
- **Failure case:** someone serialises the settles again. With three stops and readbacks of about 0.4 s, the third would need about 1.2 s, past the owner's 1.0 s, and the suite stays green.
- **Fix:** send three stops during a slow first readback, and require that the second and third share one readback and all finish within 1.0 s. The current bound is core's 1.5 s, and `owner.handle` skips the server's 1.0 s limit.

`[P3]` `src/tarsos/servo.py:953`: no test needs the "ticket is complete" condition.
- **Evidence:** with `_disarm_completed >= ticket` replaced by `True`, the settle pair, safety stop, shield, disarm ticket, readback and `test_servo` files I ran all pass.
- **Why it is not a live bug:** `_safety_settle` has already waited for the ticket. The other two callers run with outputs on.
- **Fix:** one unit test where `request_disarm(readback=True)` on an idle, unticked loop must give `stop_settled(ticket) == False`.

`[P3]` `src/tarsos/core.py:3330-3339` and `:3449`: the worker's gate can forget an earlier bar.
- **Cause:** `_barred_turn_id` is a single slot that a later press overwrites, and `_stop_records` drops entries after 16. The docstring's "only set, never removed" is therefore not true.
- **Failure case (from reading the code, not reproduced):**
  1. A worker holding turn N's `voice_start` stalls.
  2. A press bars N, and its stop and abort are lost.
  3. A new turn N+1 begins and there is a second press, which moves the bar to N+1.
  4. The worker resumes, passes the gate and sends for N, if the request has not expired.
- **Severity:** it needs several failures within a couple of seconds, so it does not block.
- **Fix:** turn ids only grow, so keep the highest barred id and refuse `turn_id <= barred`. This still leaves B14's new request free. Correct the docstring.

`[P3]` two sentences say the wrong thing.
- `docs/deployment.md:1463`: "Then the settle waits at most 1.0 s for its verified disarm and the answer is `unconfirmed`" reads as always `unconfirmed`. It should say "if the disarm is not verified in that time, the answer is `unconfirmed`".
- `tests/test_m5g3b2a_outcomes.py`, OPEN-4: the press during ATTENDING "bars and ends that turn". The press bars it but does not end it.

**What I checked**
- **Movement sends:** `_send_movement_rpc` is core's only sender of `voice_play`, `voice_accept` and `voice_start`. All three refusal paths end the request. With its gate removed, all three new hold tests fail.
- **Stop threads:** each stop has its own thread and budget. A later real answer is only logged, so core errs towards "can't confirm". The awaiters either shield the future or use `asyncio.wait`, so none cancels it. Closing is bounded. The unlocked gate read from a worker is safe apart from the P3 above.
- **`stop_settled`:** I found no way for it to say settled while an output is or may come on. A newer arm is still caught by the pending-arm and newer-holder checks. The end-of-run and end-of-probe callers behave as before.
- **Settles without the lock:** ending a holder twice and disabling the session twice are harmless. More than four simultaneous stops still queue in the owner's pool, which can only give `unconfirmed`.
- **Matcher:** the word lists, prepositions and determiners match the contract. `stop½` and `stop²` give `stop`, and composed and decomposed accents give the same word.
- **Rows and docs:** the checker now asserts session, history, memory, and aborts separately from releases. R6 asserts the owner's stop-time refusal. R6 now says the session ends, which comes from the existing core abort ending it.
- **Tests run:** all `test_m5g3b2a_*` files and `test_m5g3b1_settle_shield.py` pass, one process at a time. I did not run the full suite, mypy or ruff.

Mutations ran on copies in my scratchpad; the checkout is unchanged at 0c5bf01.

SIGN-OFF: APPROVED — the round 1 P1 and P2 findings are closed and I found no new P0-P2; four P3 notes on test strength, an edge case in the bar and wording
