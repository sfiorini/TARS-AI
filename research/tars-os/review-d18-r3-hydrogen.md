# D18 entry points — round 3 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `4f5acaf..a696a19` (9b8c82f, ab56045, 998bfa7, a696a19). **SIGN-OFF: APPROVED**.
- [P2] arm-expiry armed-hit path — FIXED (expiry before the armed branch; falls into always-on
  feed with cooldown/latch/failure reset; RED tests reproduced on 4f5acaf; straddle preserved).
- [P2] connect-sync dead no-op — FIXED (`BusServer.on_connect` in `_handle_conn` after
  `_clients.add` before any await; core `_on_bus_client_connect` from World; dead start broadcast
  removed; RED reproduced on 4f5acaf for bus/core/serve_audio convergence). Note: callback
  exception survival + oversize frame drop verified in-process, no unit tests for those branches.
- [P3 subq] toggle splice — FIXED (no-op unchanged; reset+cooldown-clear on change unarmed;
  armed guard preserved; no-detector error on transition only; RED reproduced).
- [P3] consistency — FIXED (`_now_ms()`; unit/STATE prose aligned; STATE counts match).
- New defects: None.
