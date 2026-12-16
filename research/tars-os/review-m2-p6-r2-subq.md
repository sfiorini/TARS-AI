# M2 P6 — round 2 delta, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `be3f580..bb10b1a`. **SIGN-OFF: REJECTED** — pacing writer: 1 P2 + 1 P3. All round-1 items
FIXED (tail guard, pacing core requirement, soak audit, EoS baseline, abort test, doctor
ActiveState/UnitFileState, deploy ordering). Also observed: full laptop suite 1093 pass / 1 fail —
`test_armed_wake_anchor_and_gate_over_bus` flaked (untouched, passes 3/3 standalone) → de-flake
incomplete for its sibling pattern.

## New defects
- **[P2] Pacing writer turns a live write failure into a silently truncated reply** — writer thread
  logs BrokenPipe, sets _proc=None/_pace_due=None, _wait_audible_tail returns True → TtsDone
  (previously TurnFailed). Fix: record writer exception under _lock; re-raise from next
  write()/audible_end() (or expose failed flag checked in _wait_audible_tail).
- **[P3] Pacing timeline not rolled back when a backpressured write is fenced** — _pace_due advanced
  at schedule time; on early return dropped chunks keep slots → next clause paced behind phantom
  audio (repro: _pace_due ≈ now+4.0 s while 10 ms queued). Fix: check fence before each append; on
  early return clamp _pace_due to end of last enqueued chunk under _lock.
