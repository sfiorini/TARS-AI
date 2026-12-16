# M3 P3 — round 2 delta, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `d60b126..e7552bb`. Re-ran full suite (1445 collected / 4 skipped match), ruff/mypy clean,
no default-path memory DB left. **SIGN-OFF: REJECTED** — 1 new P1 + 0 other new defects.
R1 disposition: all 11 findings FIXED (item 1 FIXED in design, caveat: production playback still
cannot complete due to the deadlock below; item 10 FIXED with residual ms-scale check-then-fetch
window before threaded backlog fetch noted as residual, not blocking).

## New defect
- **[P1] Reminder tail-wait deadlocks the TTS worker on a real playback timeline** (= Hydrogen P0).
  `_wait_audible_tail` holds non-reentrant `_lock` while `_still_live()` calls `matches` closure =
  `_reminder_matches` which re-acquires `_lock`. Production `PwPlayBackend` paces by default
  (`pace=True`) → tts-reply-player thread deadlocks on first completed reminder; all later TTS
  wedged. Reproduced with repo's `_player_with_audible_end` (`wait_idle(3) → False`, only
  ReminderFirstFrame; faulthandler at tts.py:2521 ← 2589 ← 2500 ← 2509 ← 2587). All new reminder
  tests use FakePlayback (`audible_end() is None`). Fix: lock-free `_matches_reminder_locked`
  callable; add `_player_with_audible_end` + reminder regression test (ReminderDone, wait_idle).
