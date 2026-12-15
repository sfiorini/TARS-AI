# D18 entry points — round 3 delta, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `4f5acaf..a696a19`. **SIGN-OFF: APPROVED**.
- [P2 H] arm-expiry fall-through — FIXED (verified red on parent 4f5acaf in scratch worktree).
- [P2 H] connect-time sync — FIXED (on_connect invoked immediately after `_clients.add` before any
  await → first frame in client FIFO, per-client; core reads World on loop; late-client and
  reconnect tests fail at parent, pass at HEAD).
- [P3 mine] toggle splice — FIXED (`OwnerSpotter.reset()` clears `_mel_frames`, `_prev_score`,
  `_last_hit`; RED reproduced on 4f5acaf; armed guard passes both by design).
- [P3] consistency — FIXED (`_inject_tap_now` `_now_ms()` RED reproduced; prose/STATE match).
- New defects: [P3] stale `EntryPointsChanged` docstring "broadcast by the core at start" —
  non-blocking polish (fixed orchestrator `3c2be6d`).
- Note: one earlier full-suite run had `test_core_and_audio_bus_integration` fail; passed in
  isolation and on two subsequent full runs — known timing-sensitive flake, not reproducible.
