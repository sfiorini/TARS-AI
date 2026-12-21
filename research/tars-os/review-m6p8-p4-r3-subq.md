# M6 P8 P4 R3 delta — subq-savant-1.4-free (max): APPROVED

Scope: `git diff cebdbab..e68ff2a` (R2 fixes), worktree
`~/.t3/worktrees/TARS-OS/m6-p8-p4-voice-r2`. Review only; no code or docs
were edited.

## R2 findings verified closed

- **P2 pre-run strand — closed.** `src/tarsos/maintenance_owner.py:478`
  schedules a watchdog at `voice_expires_at + 2.5`; `:561-600`
  (`_expire_unstarted_voice_request`) tombstones, revokes, verified-disarms,
  resumes only when disarmed and certain, and publishes a correlated `faulted`
  interactive result. `src/tarsos/core.py:2951-2990` reconciles an
  accepted-but-never-running request against owner status, aborting a matching
  owner and terminalizing otherwise. Evidence:
  `test_unstarted_accepted_voice_expires_and_releases_runtime_fence`,
  `test_accepted_voice_without_running_health_has_bounded_reconciliation`.
- **P3 phase-clock/scheduling flake — closed.** `src/tarsos/maintenance.py:275`,
  `318-321`, `391-394` adds `start_on_first_observation`, used by
  `src/tarsos/maintenance_owner.py:1079`, so the phase deadline begins at the
  first observed active frame. Arm, lease, first-output, and approval guards
  are unchanged (`maintenance_owner.py:1096-1200`), and per-phase deadlines are
  still enforced from that first frame (`maintenance.py:396`). The
  pre-first-frame interval remains bounded by the 30 s active lease, staging
  lease checks, the 2.5 s start RPC timeout, and the first-output guard.
  `left_hi` integrated branch passed 3/3 (2.60–2.64 s).
- **P3 servo-exit wiring — closed.**
  `test_serve_servo_fault_notifies_owner_and_publishes_correlated_voice_fault`
  drives `serve_servo` → `MaintenanceControlServer.notify_servo_exit` →
  `owner.servo_exited` and asserts correlated `faulted` health.

## R2 delta regression check

No new P0–P3 defects found. Start commitment is core-only, one-use,
reducer-confirmed, and consumed before `_run` (`src/tarsos/core.py:2806-2850`,
`src/tarsos/servo_main.py:390-395,483-489`,
`src/tarsos/maintenance_owner.py:553-577`); commit rechecks submitted THINKING
under the runtime lock (`servo_main.py:465-476`); disconnect drops uncommitted
reservations/commitments while preserving committed ownership
(`servo_main.py:551-565`); negative start responses abort and the post-abort
acceptance path starts and monitors (`core.py:2812-2850,2895-2905`). Test-only
expiry changes do not touch product deadlines (`movement_voice.py` unchanged).
Focused 5-file suite passed 383 tests; mutation suite killed 14/14.

SIGN-OFF: APPROVED
