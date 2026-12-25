# M5-G3b part 2a code review R7 (Sonnet)

Review is finished and I'm writing it up: no P0–P2, three P3s.

**Round 7 review of f1f1269 (diff from 96b3780)**

**Round 6 findings**
- **Point 1, older settle and newer withdrawal record: closed.** The record is ignored whole for a holder reserved at or after the stop, so it isn't counted, doesn't touch the session and isn't cleared. A holder reserved before the stop is still covered. The probe's `stop_token` is now set before any end can reach the probe. The test fails on 96b3780.
- **Point 2, skipped operator disarm: closed.** `_disarm` picks the holder, ends it and requests the disarm in one owner-lock section, and no longer calls `_abort`, so there is no loop. The held-abort test fails on 96b3780 and 1621508.
- **Full tombstone table: closed.** It no longer stops a disarm or the abort of a live holder, and both rows fail on the older source.
- **Point 3, queued-arm test: closed.** It now waits for the abort's own ticket and then for a listener registered after the owner's. I did not mutate the listener to prove it goes red.

**Findings**

**[P3] `tests/test_m5g3b2a_r6_settle_and_disarm.py:107`: the newer-holder test does not catch the defect it names.**
- **Why:** it holds the disarm before its first lock acquisition, so the old hand-over code also reads the newer holder. It passes against the 96b3780 `maintenance_owner.py`.
- **Failure case:** reintroducing a read-then-hand-over split would leave this test green.
- **Fix:** the single section removes that gap, so either say in the docstring that this is effectively a sequential check, or add a hook between a read and the end. The held-abort test remains the real regression guard.

**[P3] `src/tarsos/maintenance_owner.py:2885`: the recovery-tail branch no longer matches "as today".**
- **Why:** the old route through `_abort` also wrote the tombstone and dropped the voice authorization and start timer before answering `recovering`. The new branch does neither.
- **Failure case:** after an operator disarm during a tail, a later abort of the same request answers `recovering` again, where it used to answer `cancel_acknowledged`. I found no effect on the servo, session or lease; this is from reading the code.
- **Fix:** do the same bookkeeping in that branch, or say in the docstring that it is deliberately skipped.

**[P3] `src/tarsos/maintenance_owner.py:2891`: a finished run in `disarm_pending` can now be recorded as aborted.**
- **Why:** the holder is ended before the disarm is verified. The old code disarmed first, so the listener could mark it `completed`.
- **Failure case:** the operator disarms in the very short window after the final readback set `disarm_pending` and before `_complete_after_verified_disarm` runs. The movement finished, but its state reads `aborted`, "disarmed by operator". I did not reproduce this.
- **Fix:** for a `_PreparedOperation` in `disarm_pending`, only request the disarm and let the listener complete it.

**What else I checked, with no defect found**
- **Outputs and leftovers:** every non-recovering path requests a disarm. Ended holders have leases revoked and voice bookkeeping cleared, and suspensions are released after the verified disarm or by the listener.
- **Answers and errors:** the answers, the probe or operation error wording, session ending and runtime resume match the old code for nothing stored, prepared, running, probe and review.
- **Lock order:** `request_disarm` under the owner lock only takes the control lock and calls no listener inline.
- **Held abort resuming after the disarm:** a cancelled runner has no phase name, so it cannot mark the ended holder as running again in the normal tail layout.
- **Older and newer stops:** `_safety_held_locked` excluding a newer reservation's servo state doesn't drop anything an older stop must cover.

**Tests run:** the new R6 file, the abort-window file, `test_maintenance_owner`, `disarm_kind` and the 2a `outcomes` file all pass. I did not run the full suite, ruff, mypy or load repeats. The checkout is still clean; the older-source runs used copies in my scratchpad.

SIGN-OFF: APPROVED — the round 6 findings are closed and I found no P0–P2 in the fixes; three P3s remain.
