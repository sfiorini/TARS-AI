# M5-G3b part 2a code review R6 (Sonnet)

I found no P0–P2 problems in the round 6 fixes. There are two P3s.

**[P3] The rewritten abort-window test no longer checks what its docstring says.** `tests/test_m5g3b1_r5_abort_window.py:187-201`

- **Why:** `loop.disarmed` is already True when the wait loop starts, because nothing has been output yet. The loop never waits.
- **No competing end:** `request_disarm` drops the queued arm (`_pending_arm = None`), so neither the guard nor an arm callback ever runs.
- **Confirmed on a copy, for both `sequence` and `probe`:** `disarmed=True` and `_pending_disarm=True` at entry. The only `_end_holder_locked` call is the abort's own, and `_end_unstarted_locked` is never called.
- **Failure case:** the test can still fail if the abort stops ending the holder before its wait. It cannot fail because something later replaces the abort's end. The other orderings in that file still cover a refusal or a raising arm.
- **Fix:** wait for `not loop._pending_disarm`, so the loop really has processed the disarm. Then reword the docstring to say the queued arm is dropped and no callback runs. Or delete the order as no longer reachable.

**[P3] An operator disarm with no request id can still be skipped in a very narrow window.** `src/tarsos/maintenance_owner.py:2812` (`_disarm` calls `self._abort()`), with `:2538-2543`

- **Why:** when a sequence is running, `_disarm` goes through `_abort()`. That path asks `_disarm_ticket_locked(prepared)`, not `None`. `_abort` also releases the lock between reading `prepared` and ending it.
- **Interleaving:** the operator disarms while run A is active. A completes and the servo settles. A newer probe or arm takes the slot before the second lock section. The abort gets no ticket and returns "aborted" without disarming the newer operation. The old unconditional `disarm(wait=True)` would have disarmed it.
- **Likelihood:** a whole new request would have to fit into a gap with no I/O. I found this by reading and did not reproduce it.
- **Fix:** have `_disarm` pass a flag into `_abort` so that this path calls `_disarm_ticket_locked(None)`.

**Round 5 findings: all closed as decided**
- **Disarm ownership:** failed start, expired start, review and abort all check who owns the servo. A newer claim can only exist after the servo has settled disarmed, so I found no skip that leaves an output on.
- **Withdrawal record:** it is stored per holder and cleared only for a holder the settle covered. It stays after `unconfirmed`, and a new reservation or talk cue clears it.
- **Abort carrying `withdrawn`:** bad payloads are refused before anything is recorded. Taking the runtime maintenance lock without the owner lock adds no lock cycle.
- **Wording, "release" rows, clock hold and comment:** done. The rig changes (wall time on the servo clock, hold from first output, `hooks_done`) weaken no row that I found.

**Other things checked**
- **Lock order:** `request_disarm` under the owner lock follows the existing owner-then-control order. A dropped queued arm has its holder ended by the caller.
- **Tests run:** these all passed: `terminal_holder`, `withdrawn_stop`, `withdraw_steps`, `disarm_kind`, the abort-window file, `outcomes`, `real_path` and `test_maintenance_owner`.
- **Not run:** the full suite, ruff, mypy and load repeats.

The checkout is unchanged; my experiments ran on a copy in my scratchpad.

SIGN-OFF: APPROVED — every round 5 finding is closed and the fixes open no P0–P2; the two P3s are a test that no longer exercises its claim and a theoretical skipped operator disarm.
