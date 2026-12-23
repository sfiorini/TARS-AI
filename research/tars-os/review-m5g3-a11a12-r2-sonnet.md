# Plan review A11+A12 R2 (Sonnet)

Round 2 review of A11/A12 at `fe61cfe` (read-only, static; I ran no tests).

The rework fixes most of round 1. One gap still defeats the fence while an arm is staging, and three new or remaining cases leave a press or a spoken stop without effect.

**Findings**

`[P1]` §3 A12 "Transport": the `status` read before `safety_stop` blocks on the locks the fence is meant to avoid.
- **Reason:** `status()` takes the owner lock (`maintenance_owner.py:248`) and then reads `servo_loop.disarmed` (`:293`), which takes `_control_lock` (`servo.py:794-795`). The servo thread holds that lock for the whole of staging (`servo.py:1214-1310`).
- **Failure:** a talk or voice arm is staging behind a blocked I2C read, and the user says "stop" or presses Stop. `status` does not answer, so core has no session or boot binding and never sends `safety_stop`. The counter and cancel signal stay unchanged. TARS says it can't confirm, then moves when the read returns.
- **Wording:** "Core gets the session and boot binding from a command that takes no owner, store or control lock and returns only those two ids (or `safety_stop` needs no binding; peer UID and socket mode still authenticate). It never calls `status` on this path. If settling cannot read the state within 1.0 s, the owner answers `unconfirmed`, with the fence already set."
- **Test:** run the staging-blocked case through the real control socket, not by calling the owner method directly.

`[P2]` §3 "Owner, `safety_stop`", step 2 and `idle`: a run in `review_pending` keeps its arms powered.
- **Reason:** for rehearsal and qualification, completion sets `review_pending` without calling `disarm()` (`maintenance_owner.py:1385-1388`). The arms stay energized until review or lease expiry. Today's `motion_cli abort` does disarm in this state (`:1624-1631`).
- **Failure:** a finger is caught when a rehearsal ends. Stop answers `idle`, nothing is cut, and "hurt" goes to the model with no "Switch me off". This also contradicts the promised "physical effect as today's abort".
- **Wording:** "In `review_pending` the stop disarms (arms FULL_OFF, measurement preserved) and leaves the operation awaiting review. It answers `stopped` if the servo was still armed and disarm is verified, `idle` if it was already disarmed." `_review` already calls `disarm(preserve_measurement=True)`, so a later review still works.

`[P2]` §3 step 1: a probe waiting for confirmation counts as "in the recovery tail".
- **Reason:** once the one-tick phase settles, the probe's `SequenceRunner` is `recovering` (`maintenance.py:417-419`). It holds the target there until `probe-confirm` (`maintenance_owner.py:1853-1854`, `1882-1883`).
- **Failure:** Stop during `observation_pending` changes nothing and says "I'm still moving back", although nothing moves back. The joint stays powered until the lease expires and latches a fault. Today's abort disarms at once.
- **Wording:** "`recovering` applies only to movement sequences. A probe in any live state is stopped and disarmed, as `abort` does now." Add `observation_pending` and `returning` to the tests.

`[P2]` §3 "Button": a press while TARS is still thinking does not stop a movement that has not been requested yet.
- **Reason:** the counter only refuses reservations that began before the press. "Cancels a pending voice movement request" covers only a request that already exists. Movement matching runs for a while in THINKING before it dispatches, and the button starts no new turn.
- **Failure:** the user says "wave" and presses Stop before dispatch. The answer is `idle`, then `voice_play` reserves with the new counter value and TARS waves. The disposition row "Work in transit" does not cover this; Sol's round 1 P1 named it.
- **Wording:** "A press also bars the current turn from starting any movement, whether or not it has been requested." Test a press between transcript and dispatch.

`[P3]` §3 step 1 against "First-write fence": the latter says "Existing maintenance and voice guards keep their current behaviour", while A12 needs every source refused.
- `arm()` also clears the cancel signal (`servo.py:966`), so a counter check that is not atomic with that clear can lose the signal.
- **Wording:** "`arm()` checks the counter and clears the signal under the fence's small lock; the maintenance, probe and voice first-output guards also check the counter. Such a refusal is a cancellation, not a fault."

**Round 1 status**

- **Resolved:**
  - L1 and L37 wording.
  - The four answers in place of the abort's return text, including repeats, failed disarm and `disarm_pending`.
  - Switch-off advice for injury reports.
  - The "still running" reply after a stop.
  - `no owner` against `unconfirmed`.
  - Matcher precision and replay.
  - Full replay table.
  - A11 rounding, model scope and authorization.
- **Accepted:** a retry may stop a later operation, with no operation id. This is justified.
- **Partly resolved:**
  - Lock-independent stop: see the P1.
  - Work in transit: see the button P2.

**What I checked**
- Both round 1 reports and `git diff f101c17 fe61cfe`.
- The staging, arm, disarm and cancel-signal code in `servo.py`, and `SequenceRunner` in `maintenance.py`.
- In `maintenance_owner.py`: status, arm, run, abort, disarm, review and probe.
- `maintenance_control.py`, and the related voice paths in `core.py`, `reducer.py` and `web.py`.
- Consistency with "Endings", "Exclusion policy", the A9 body facts, §4 and §5: I found no contradiction beyond those above.

SIGN-OFF: REJECTED — the binding read before `safety_stop` blocks during staging so the fence may never be set, and a stop still has no effect in `review_pending`, on a waiting probe, or before a movement is dispatched.
