# M5-G3b part 2a code review R8 (Sonnet)

Round 8 review of `756ca96` against `f1f1269`: the round 7 findings are closed, and I found nothing at P0–P2. I have three P3s.

**Round 7 findings**
- **Completion overwriting an end (Sol P2): closed.** The ended check and the write now share one owner-lock section. An ended holder only gets the servo disarmed, and the listener frees the slot and resumes the runtime. A failed readback still wins over an abort.
- **No tombstone in the recovery tail (Sol and Sonnet): closed.** The shared helper records it and drops the voice authorization and start timer. I found nothing in the running voice tail that needs either.
- **`disarm_pending` ended as aborted (Sonnet): closed.** The holder is left for its own verified disarm, and a probe still ends the session.
- **Newer-holder test (both): closed as decided.** The docstring now claims only the entry order. I did not repeat the temporary split-section check.

**P3 findings**

**[P3] `tests/test_m5g3b2a_r7_ended_holders.py:73-116`: two of the six completion cases cannot fail for the reason they name.**
- **Reason:** `test_play-stop` and `voice_play-stop` pass on the `f1f1269` source. The other seven cases in the file fail there, as they should.
- **Failure case:** with the old code, the completion writes `disarm_pending` over `aborted`. The stop had set `prepared.aborted`, so the listener writes `aborted` back and every final assertion holds.
- **Fix:** also assert `not holder.last_readback_ticks`. It is empty by default, and only the completion branches write it.

**[P3] `tests/test_m5g3b1_r4_settle.py:166,182`: the "newer arm waits at the lock" assertion is always true.**
- **Reason:** the test's own wrapper holds the arm before it takes the real lock. `release_arm` is set only after the settle returns, so `done_at_return` is False whether or not the settle holds the lock.
- **Failure case:** `owner._lock` could stop excluding the arm and this line would stay green. Only the `box["owned"]` assertion checks the lock.
- **Fix:** drop the assertion and the docstring's "waits there" claim, or say that ownership is the only proof.

**[P3] `src/tarsos/maintenance_owner.py:2038` (and 2058): stale lock comments.**
- **Reason:** line 2038 still says "no owner lock is taken inside it (R4 point U)", but line 2015 now takes one inside `prepared.lock`.
- **Failure case:** a later change trusts the comment and takes `prepared.lock` while holding the owner lock, which would invert the order and can deadlock.
- **Fix:** say that the success completion takes the owner lock inside `prepared.lock`, in the documented order.

**What else I checked, with no defect found**
- **Lock order:** `prepared.lock`, then owner lock, then control lock matches the documented order. I saw no path that takes `prepared.lock` while holding the owner lock.
- **Inline listeners:** `disarm()` only requests; the listeners run later from the loop's apply step. A waiting stop holds no owner lock.
- **Open rehearsal review:** the loop now takes the owner lock on each frame there. I saw no owner-lock holder that waits on the loop.
- **Probe guard (`ended_first`):** removing it turned nothing red in four test files (R7, R6, `maintenance_owner`, R6 disarm). From reading the runner, every end through `_end_holder_locked` cancels a live probe runner, so the guard looks defensive only. I stopped a wider mutation run after 10 minutes, so it gave no result.
- **Disarm table:** I checked it by reading and found no wrong row. The "recovery tail" row (`review_pending`, slot held) holds only for a rehearsal. A voice tail ends `aborted` with the slot free, and `TEST_PLAY` looks the same from the code. `TALK_CUE` has no row of its own.

**Tests run at `756ca96`:** the R7 file (9 passed), the R6 settle-and-disarm file (12 passed) and the R4 settle file (3 passed). I did not run the full suite, ruff, mypy or load repeats. The old-source and mutation runs used a copy in my scratchpad, and the checkout is still clean.

SIGN-OFF: APPROVED — the round 7 findings are closed as decided and I found no P0–P2 in the fixes; three P3s remain (two test weaknesses, one stale comment).
