# M6 P8 P4 R4 delta — subq-savant-1.4-free (max): APPROVED

Scope: `git diff e68ff2a..f75beea`, worktree `~/.t3/worktrees/TARS-OS/m6-p8-p4-voice`. Prior
verdict: R3 APPROVED at `e68ff2a` (`review-m6p8-p4-r3-subq.md`).

Findings raised after that approval — all resolved:
- **R3 P0 generic `run` bypass** — dispatch rejects `VOICE_PLAY`; the shared `_run` boundary
  additionally requires an opaque one-use token minted only in `_voice_start` after commitment
  consumption, matched and cleared under the owner lock immediately before authority consumption.
- **R3 P1 expired pre-run start** — absolute deadline enforced under the same lock that consumes
  the arm grant; watchdog shares the lock, so no accept-vs-watchdog TOCTOU.
- **R3 P1 core reconciliation attribution** — progress/terminal states accepted only when session,
  boot, `VOICE_PLAY` and request id all match; mismatch faults the voice conversation without
  aborting the unrelated owner operation.
- **R4 P1 concurrent generic `run` race** — closed by the invocation token; barrier test pauses the
  authorized start post-consumption, attempts both paths, then confirms the authorized start
  reaches `running` with a burst and no owner fault.

Independent bounded verification: `test_generic_run_cannot_bypass_voice_start_commitment`,
`test_generic_run_cannot_steal_an_inflight_authorized_voice_start`,
`test_late_voice_start_is_rejected_at_owner_acceptance_boundary`,
`test_unrelated_owner_state_is_not_attributed_to_accepted_voice[running|completed]`,
`test_integrated_clock_advances_only_from_servo_loop_thread` all passed; focused
`tests/test_maintenance_owner.py tests/test_voice_movement_core.py` 143 passed; ruff/mypy clean on
changed files; `git status`/`git diff --check` clean; test-clock change confined to the fixture.

SIGN-OFF: APPROVED
