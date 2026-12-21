# M6 P8 P3 R5 delta — iceman (high, fallback): APPROVED
Scope: `git diff c41246d..5a36dde` (`src/tarsos/servo.py`, `tests/test_servo.py`, +57/−2).
- R4 P2 fix verified (resolved): `servo.py:1041-1055` gates both post-`_step()` observer and active health refresh on `not self._faulted and not self._is_disarmed`.
- Completeness check: no other active-maintenance post-step active-health/observer publish site in the disarmed-startup branch.
- Regression test `test_mid_frame_review_expiry_never_republishes_active_health` valid and passed targeted bounded run.
- Residual/new findings: none.

SIGN-OFF: APPROVED
