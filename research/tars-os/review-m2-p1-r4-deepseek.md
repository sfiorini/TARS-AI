# M2 P1 (tars-audio) — round 4 delta, opencode/deepseek-v4.1-flash-free (variant high)

Scope `db03d97..HEAD`.
- P1 superseded/timed-out recovery closes newer backend — **FIXED** (`_raise_if_aborted_locked`
  gen + shutdown + fault under `_lock`; abort before reopen-close and remaining<=0; except no
  flag clearing; tests red pre-fix).
- P1 recovery spawns after shutdown / while faulted — **FIXED** (`_recovery_gen += 1`,
  `_open_backend` refuses `_shutting_down`, `_faulted` in abort poll + success commit; tests red
  pre-fix).
- P3 FileCaptureBackend / PwRecordBackend EOF partial — **FIXED** (lock + generation re-check;
  discard tests red pre-fix, companions guard over-discard).
New defects: none (lock order `_lock → _backend_lock → backend-internal` holds; all
`_recovery_gen` bumps close the backend under the same `_lock`).
Verification: 670/2 skipped, ruff clean, mypy strict 13 files; 6 timing-sensitive tests ×5 passes.

**SIGN-OFF: APPROVED**
