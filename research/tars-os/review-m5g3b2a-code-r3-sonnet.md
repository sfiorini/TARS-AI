# M5-G3b part 2a code review R3 (Sonnet)

**Code review round 3, `0c5bf01..a39b2d2`: no P0 to P2 findings, two P3s.**

**Findings**

`[P3]` `src/tarsos/maintenance_owner.py:1013`: no test needs the withdrawn check in the `voice_start` wait loop.
- **Evidence:** on a scratch copy with that check replaced by `if False:`, all the `paused_past` cases in `test_m5g3b2a_real_path.py` still pass.
- **Why:** the runtime has already dropped the commitment. The request fails anyway with "commitment is unavailable" after 0.75 s, and the test only asserts `error:` and no `running`.
- **Failure case:** someone removes the check. A withdrawn start then waits out the deadline, and its holder stays `prepared`, with the core runtime suspended, until the expiry timer. The decision was that it ends at once. No movement can start either way.
- **Fix:** in the `voice_start` cases, also assert the "withdrawn" text and that the holder has ended and the runtime is no longer suspended.

`[P3]` `src/tarsos/maintenance_owner.py:1012-1017`: a deliberately withdrawn start is recorded as a fault.
- **Cause:** `_terminalize_failed_voice_start` sets the holder to `faulted`, while the run step records the same event as `aborted` (line 1740).
- **Interleaving:** `voice_start` is in transit, the person presses stop, and the bus withdrawal is handled before the `safety_stop`. The holder becomes `faulted`, with no maintenance fault latched.
- **Effect:** the status shows a fault for a normal stop. The settle may then find nothing held and answer `idle` instead of `stopped`. That is still true, since nothing moved.
- **Fix:** end this holder through `_end_holder_locked(prepared, "aborted", reason)`, then release what it suspended.

**Round 2 findings**
All are closed as decided.
- **Withdrawal:** core publishes it before the stop is sent and in every abort, and it goes over the bus. The runtime refuses authorizations and commitments that arrive late. The owner checks at play, accept, start, arm and run.
- **Grow-only bar:** turn ids are never reset after `start()`, so new turns stay free.
- **Deadline:** there is one absolute deadline. With the 0.05 s floor, a late stop is still sent.
- **Repeat window:** it is judged at the decision and never moves back.
- **Tests and docs:** B14 now uses the same acknowledgement's `AudioReady`, and the wording is corrected.

**New problems I looked for and did not find**
- **Wrong withdrawals:** request ids are fresh each time, so a new request is unaffected by earlier ones or by the 64-entry limit. Withdrawing a running movement changes nothing.
- **Reconnect:** a bus disconnect already clears authorizations and commitments.
- **Lock order:** it stays owner lock, then the runtime's maintenance lock, as `voice_owned` and `commit_voice` already do.
- **Leftovers:** refusals at arm and run revoke the lease and release the suspension. A refused accept is cleaned up by the abort, or by the expiry timer if the abort is lost.

**Tests**
- **Run:** the `test_m5g3b2a_` files `withdrawal`, `withdraw_steps`, `real_path`, `settle_pair`, `bar`, `settle_ticket`, `core_stop` and `outcomes` all pass. I did not run the full suite, mypy or ruff.
- **Mutations:** tests fail when I remove core's withdrawal or the owner's play or accept check. They also fail when I put a settle lock back or judge the repeat window at entry. Only the start check survived.

The mutations ran on copies in my scratchpad; I changed nothing in the checkout.

SIGN-OFF: APPROVED — every round 2 finding is closed as decided and I found no new P0-P2; two P3 notes on the voice_start withdrawal path
