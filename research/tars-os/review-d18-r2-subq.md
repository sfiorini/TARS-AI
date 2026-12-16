# D18 entry points — round 2 delta, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `755d2c0..4f5acaf` + evidence 22d2a99f. Local: 1251/3 skipped, mypy 21 files, ruff clean.
**SIGN-OFF: APPROVED** — all round-1 items FIXED except two PARTIALs (test-only `_inject_tap_now`
monotonic vs `_now_ms`; doctor env-compare skipped by decision / boot-reconnect resync best-effort)
and one new P3:
- **[P3] Always-on toggle-off→on splices pre-gap mel frames** — `_set_always_on_locked` changes flag
  without resetting detector; while off no feeds but OwnerSpotter keeps `_mel_frames` (5.12 s) and
  `_prev_score`; a hit needs two consecutive scores ≥ threshold → first post-gap score can pair with
  last pre-gap one across an arbitrarily long gap (probabilistic false accept). Fix: on actual change
  with `_arm_id is None` reset detector + clear `_wake_cooldown_until_s`; log no-detector error on
  transition only, not every PlayAck stamp.
Notes: 47-key v2 headers written by round-1 code are now rejected (unreleased format); STATE.md:117
still stale; measurement script only on Pi.
