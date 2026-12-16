# M2 P1 (tars-audio) — round 4 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `db03d97..HEAD` (3 commits: beccc9e, 7092bb4, daa7ba2).

- P1 superseded/timed-out recovery closes newer backend — **FIXED** (`_LockedBackendProxy.open/close`
  gen + shutdown + fault check under `_lock`; abort checked before close on reopen/remaining<=0;
  except no longer clears `_backend_open`/`_linked`; tests fail pre-fix).
- P1 recovery spawns after shutdown / while faulted — **FIXED** (`_recovery_gen += 1` in
  `_enter_fault_locked`; `_open_backend` refuses `_shutting_down`; abort + success commit fenced on
  `_faulted`; three tests).
- P3 FileCaptureBackend close-during-read / PwRecordBackend EOF partial — **FIXED** (lock +
  generation re-check; four tests).

New defects: none.
**SIGN-OFF: APPROVED**
