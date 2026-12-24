# Code review G3b1 R4 (Sonnet)

Round 3's findings are all closed in the code, but this round brought in two new faults, both from the new pre-output callbacks in rule 2. Each reproduces with the simulated driver and behaves correctly at 28ba3c6.

**Findings**

**[P2] A stop on a queued probe answers `stopped`, then blocks every movement arm** ([maintenance_owner.py:2762](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:2762), with `:1162`, `:2459`, `:2189`)

- **Cause:** `probe_unstarted` now ends a cancelled probe as `aborted`. `_arm`, `_disarm` and `_abort` treat only `completed` and `faulted` as a finished probe.
- **Interleaving:**
  1. `probe_start` queues the arm.
  2. The stop's fence runs.
  3. The loop takes the arm, sees the cancel signal and marks the probe `aborted`.
  4. The settle skips the probe, because it is no longer `running`, and answers `stopped`.
- **Reproduced:**
  - The next `_arm` raises `another probe operation is still active`.
  - The operator's `disarm` returns `cancelled_before_accept` and does nothing.
  - The arm after that is refused the same way.
- **Effect:** maintenance, voice and talk arms all go through `_arm`, so all are refused until a new probe or a restart. Nothing moves.
- **At 28ba3c6:** the probe ended `faulted` and the next arm was accepted.
- **Fix:** use `_holder_finished(self._probe)` at every "is the probe finished" check (`:1162`, `:1180`, `:2189`, `:2459`, `:2620`).
- **Test to add:** a queued probe, a stop, then a successful new arm.

**[P2] After a lease expires before first output, `disarm` raises `RecursionError`** ([maintenance_owner.py:1644](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:1644), with `:2461-2464`)

- **Cause:** the old expiry path ran `expire()`, which faulted the runner. `unstarted` marks the operation `faulted` but leaves `runner.state == "running"`.
- **Loop:** `_disarm` sees a running runner and calls `_abort()`. `_abort` finds no live target and calls `_disarm()` again.
- **Reproduced:** arm with `lease_s=1.0`, hold the loop for 1.2 s, release it, then send `disarm`. At 28ba3c6 `disarm` returns normally.
- **Reach:** this needs the loop or the first-output guard to stall past the lease. The owner is already fault-latched and the servo disarmed, but the disarm command itself crashes.
- **Fix:** in `unstarted`, end the runner too (`runner.stop` if cancelled, `runner.fault` if not). Also have `_disarm` skip operations that have already ended.
- **Related, older:** a refusal that isn't an expiry (for example a changed binding) left the runner running before this round too. The same fix covers it.

**[P3] The schedules miss the probe wedge** ([test_m5g3b1_stop_schedules.py:731](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b1_stop_schedules.py:731))

- The end-state check looks at the slot, runtime and faults, but never tries a new operation.
- **Fix:** after each schedule that latched no fault, require that a fresh arm is accepted.

**Round 3 findings**

All are closed in the code, not only in tests:

- **Sol:**
  - the stop answered without a readback
  - a cancelled start recorded as `faulted`
  - the runtime left suspended after a staging fault
  - an ordinary disarm completing while dropping a queued arm
  - the lenient test oracle and coverage
  - the two weak assertions
- **Sonnet:**
  - `unconfirmed` during staging
  - the schedule moments never reached
  - fix decision 5 only half in the code
  - the late release that could be lost

**The three rules**

- **Rule 1 (fresh readback):** holds on the paths I traced, including the publish window and waiters when the loop has faulted.
- **Rule 2 (cancelled is `aborted`):** holds as stated. The two P2s are side effects of it.
- **Rule 3 (one release place):** holds. I found no holder released too early. A second suspension can't be taken while one is still listed, and the voice holder is listed at the commit.

**What I checked**

- I read the product diff, the changed existing tests (each change looks right) and the main parts of the new tests.
- These nine files passed, one process at a time: `r3_cancel`, `r3_readback`, `r3_release`, `r4_settle`, `r4_talk_tail`, `voice_holder`, `probe_sensor_guard`, `stop_schedules` and `stop_schedules_full`.
- `r4_settle` passes with one unhandled-thread-exception warning, from the newer arm its own test expects to be refused.
- I did not run the full suite or repeat the mutant checks.
- The checkout is unchanged, and I made no robot or network calls.

SIGN-OFF: REJECTED — the new cancelled-probe state blocks all later arms and swallows `disarm` after a `stopped` answer, and a pre-output lease expiry now makes `disarm` recurse; both are reproduced regressions from 28ba3c6.
