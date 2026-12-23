# Plan review A11+A12 R3 (Sonnet)

No P0–P2 findings. All points from both round 2 reports are resolved or reasonably disposed of, and the changes are implementable as written. I found no path to a deadlock or a false "Stopped.", judged by reading the code.

**Round 2 points**

| Point | Status |
|---|---|
| `status` read blocks before the stop | Resolved. `safety_stop` needs no binding, and the fence takes neither the owner nor the control lock. |
| Late-write check covered talk only; `arm()` cleared the signal | Resolved. Every staging burst of every source checks the counter. Check and clear in `arm()` happen under the small lock. |
| Requests in transit; button pressed before dispatch | Resolved: issue time compared with stop time, and the current turn is barred. |
| Probe waiting for confirmation counted as recovering | Resolved. |
| `review_pending` with powered arms | Resolved. |
| `disarmed` flag true during staging | Resolved: no pending or running arm, and the disarm for this stop reported complete. |
| Caught or hit while idle; cue in a matched turn | Disposition justified. Reports without "your" plus a limb word still reach the model, which has the A9 switch-off rule. |
| Fallback model (A11) | Disposition justified by the owner's written statement. Not reopened. |

**Findings (none blocking)**

`[P3]` §3 A12 step 2, "At most the one burst or frame already past its check is written".
- **Reason:** only staging bursts are checked. After activation, `_step` keeps writing frames until settlement calls `disarm()`. The runner is stopped by then, so these frames hold position.
- **Failure:** a test or reader takes the sentence to mean no write at all during the action after the fence.
- **Wording:** "At most one staging burst already past its check is written; active frames until the disarm only hold position."

`[P3]` §3 A12 step 1 and step 4, stop during a rehearsal or qualification recovery tail.
- **Reason:** completion sets `review_pending` without disarming (`maintenance_owner.py:1385-1388`).
- **Failure:** the answer is `finishing`, the tail ends, and the arms stay powered until the lease expires or someone presses Stop again. Nothing claims "Stopped.", and today's abort behaves the same way.
- **Wording:** "A rehearsal or qualification whose tail a stop found running is disarmed when the tail completes, measurement preserved."

`[P3]` §3 A12 steps 3 and 4, `review_pending` after its disarm.
- **Reason:** `_apply_disarm` clears the lease-expiry callback, which today resumes the runtime for a finished run awaiting review. The run also still counts as "an operation was held".
- **Failure:** voice movement stays refused until the operator reviews or aborts, and each later stop answers "Stopped." although nothing is powered. Both err on the safe side.
- **Wording:** "After the verified disarm the runtime resumes, as expiry does today; a disarmed run awaiting review does not count as held."

**What I checked**
- All four earlier reports and `git diff fe61cfe 2c985f1`.
- `servo.py`: arm, disarm, staging and its cancel path, `_step`, and `send_burst` with `before_write` (`BurstRefused` is caught by the staging handler).
- `maintenance.py`: `SequenceRunner`.
- `maintenance_owner.py`: status, run and its guards, abort, disarm, review and probe.
- `maintenance_control.py`: `_serve_client`, `_dispatch` and the client send.
- The related voice paths in `core.py`, and `step_candidates` in `height_pairing.py`.
- Consistency with "Endings", "First-write fence", "Exclusion policy", the A9 body facts, "Route (A7)", §4 and §5: no contradiction found.

This was a static, read-only review. I ran no tests and changed nothing. I did not re-read `reducer.py` in detail, because the changes do not alter the reducer path.

SIGN-OFF: APPROVED — every round 2 P1/P2 is resolved or justified, and only three non-blocking P3 wording points remain.
