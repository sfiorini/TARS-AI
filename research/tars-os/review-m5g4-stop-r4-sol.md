# M5-G4 Stop page code review R4 (Sol)

No round-four findings. Both round-three P2s are closed.

- With both clocks rounded to 100 ms and offset by 50 ms, `4655f37` timed out at 4.25 s and rejected a valid reply at 4.5 s. `fd71a18` displayed “Stopped.” for that reply and timed out at 5.0 s when no reply arrived.
- The deployment guide now matches the tested token behavior. An interior ASCII space is sent as typed, and an interior tab is refused before sending.
- All 88 Stop page tests passed. Four targeted assertions failed against `4655f37` as expected. The tests and diff review found no new lost press or stale reply replacing a newer result. The checkout remained clean. Verification used the local harness.

SIGN-OFF: APPROVED — Both round-three findings are closed, and the fixes introduced no blocking regression.
