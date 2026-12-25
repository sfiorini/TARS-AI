# M5-G3b part 2a code review R5 (Sonnet)

I found no P0 to P2 problems, and all the round 4 findings are closed as decided. There are four P3s, the first of which is a real flaky test.

**P3-1. `tests/m5g3b2a_servo_rig.py:566-571` (with `:503-510`): the clock hold can freeze an arm before it is queued.**
- **Cause:** the owner sets `state = "running"` before it calls `servo.arm()`. `wait_for_owner_state("running")` then holds the servo clock. If the loop is between frames (`now < next_t`), it keeps sleeping on the frozen clock and never takes the pending arm.
- **Effect:** S20, H15 and B15 fail with "the first burst's gate read never began". S1, H1 and the other "in action" waits fail at `wait_for_first_output`.
- **Proof:** in a copy, I slept 0.3 s before `ServoLoop.arm`. S1, H1, S20, H15 and B15 all failed.
- **With the hold off:** with the same delay, three runs of those five passed. A first control run had one H15 failure whose message I did not capture.
- **Unmodified code:** H15 failed once in my first run of the outcomes file. Under load from twice as many busy processes as CPUs, it failed this way in 2 of 47 runs.
- **Impact:** test only. It fails loudly and cannot make a row pass wrongly, so it does not block.
- **Fix:** don't hold in `wait_for_owner_state`. Hold in `wait_for_first_output`, after the first burst. The before-first-output rows already stand at the gate read and need no hold.

**P3-2. H14 and its 1 s delayed variant can still answer `unconfirmed` under that load.**
- **Frequency:** 2 failures of the delayed variant in the 47 runs above, and 1 failure in 98 further `-k H14` runs.
- **Cause, from the one instance I logged:** the disarm had verified, but the owner had latched "INA260 sample gap exceeded the maintenance limit". The answer is therefore correct for the product.
- **Not established:** whether the clock hold causes that gap. Don't count the H14 flake as fully cured.

**P3-3. `src/tarsos/maintenance_owner.py`, `_abort` and `_disarm_failure`: the same unlocked disarm pattern remains.**
- **What:** the fix brief asked about the code near old line 2547, which is this helper, and it was not changed.
- **Race:** an abort of request A reads `_prepared` under the lock, releases it, then disarms. If A ends and a newer arm is queued in between, that arm is dropped.
- **Severity:** it needs a whole new request inside a gap with no I/O, and it can only turn outputs off. It predates this round; I judged it by reading and did not reproduce it.
- **Fix, if wanted:** check the holder and call `request_disarm` in one owner-lock section, as `_review` now does.

**P3-4. `src/tarsos/maintenance_owner.py:1860`: a comment is wrong.** "Only a voice arm has this fence" is not true, because talk arms have a first-write predicate too. The code is correct; only voice reaches that rewrite through `unstarted`.

**Round 4 findings**
- **First burst order:** the predicate now runs first, then the stop gate and cancel checks. When both refuse, only the stop's path reports. The talk completion reason stays true.
- **Failed start, expired start and review:** the holder check and `request_disarm` share one owner-lock section, and the wait is outside it. I found no skipped disarm that leaves an output on, and no holder, lease, timer or suspension left behind. The review path I judged by reading.
- **Send bound to its start:** all three sends pass the epoch, and it is checked together with the bar.
- **Tests and reason text:** both are closed.

**The withdrawal record**
- **Two stops at once:** both answer `stopped`, because the record is consumed only at decision time, and the repeat window covers any later stop.
- **Newer holder and 5 s window:** a newer claim or talk cue clears the record, and `unconfirmed` still wins.
- **Lock order:** owner lock, then the runtime's maintenance lock. I found no cycle.
- **Record left after `unconfirmed`:** a following stop says `stopped` only if its own new readback verifies and nothing is unsafe.
- **Record set inside a settle:** the repeat window already covers it, so it does no harm.

**Tests run:** `withdrawn_stop`, `terminal_holder`, `withdraw_steps`, `first_write`, `bar` and `real_path` passed. `outcomes` had the one H15 failure, then passed on rerun, and H15, S20 and B15 passed 30 further targeted runs. I did not run the full suite, mypy or ruff. The checkout is unchanged, and my experiments ran on copies in my scratchpad.

SIGN-OFF: APPROVED — every round 4 finding is closed and I found no P0-P2 in the fixes; the four P3s are a rig race, a load flake, a narrow older abort window and a comment.
