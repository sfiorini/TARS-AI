# M5-G3b part 2a code review R4 (Sonnet)

I found no new P0 to P3 problems in `a39b2d2..d60c944`, and all five round 3 findings are closed as decided.

**Round 3 findings**
1. **Check at the first write: closed.** The voice arm's `first_write` predicate runs once, at the first real burst, under the control lock and then the driver write lock. A refusal disarms and then calls `on_unstarted` once, so the holder ends `aborted`, its leases are revoked, the suspension is released and nothing latches.
2. **Withdrawn `voice_accept`: closed.** `_end_withdrawn_voice` is used by accept, start and run, and acts only while that holder is still the current one.
3. **Withdrawn start: closed.** It now ends `aborted`, not `faulted`.
4. **Per-boot reset: closed.** `_motion_barred_through` and `_stop_records` are cleared with the new World. The state that is kept is not keyed by turn, and `core.stop()` waits for outstanding stops and cancels the other tasks.
5. **Docs sentence: closed.** It now matches the behaviour.

**What the fixes could have opened**
- **`on_unstarted`:** the refused flag is set only when the predicate itself refuses, so there is no second call. A stop, abort or disarm that gets there first leaves ending the holder to its own path. A stopping loop leaves it to `servo_exited`, as before.
- **Extra first-burst checks on voice arms:** a cancel or pending disarm now stops the burst before it is written instead of after. Whoever cancelled still ends the holder.
- **Disarm failing after a refusal:** the servo latches the fault and becomes uncertain, so the suspension is not released. `on_unstarted` still ends the holder.
- **Disarm listener:** it runs before `on_unstarted` but acts only on `disarm_pending` or ended holders, so it leaves this `running` one alone.
- **Lock order:** store writer lock, control lock, driver write lock, then the runtime's maintenance lock. I found no holder of the maintenance lock that waits for the driver.
- **Talk and probe arms:** talk arms still report through their completion, and the probe path is not in the diff.

**Tests**
- `withdraw_steps`, `real_path`, `bar`, `first_write` and `withdrawal` all pass. I did not run the full suite, mypy or ruff.
- On scratch copies I removed, one at a time, the voice predicate, the accept helper call, the start check, the boot reset and the refusal report. Each made a named test fail.
- The changed part 1 test is not weakened. It replaces the old "needs a completion" rule, which is now intentionally gone, and asserts no burst, one cancellation report and no fault.
- The checkout is still clean.

A note, not a finding: after a first-write refusal the holder's reason reads "refused by the first-write fence before the first output" and does not say "withdrawn". For a voice arm, that predicate only refuses on withdrawal.

SIGN-OFF: APPROVED — every round 3 finding is closed as decided, and I found no new P0-P3 in the fixes.
