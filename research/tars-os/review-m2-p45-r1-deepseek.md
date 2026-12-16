# M2 P4.5 — round 1 review, opencode/deepseek-v4.1-flash-free (variant high)

Scope `e1387b9..4e785dc`. Focused tests 79 passed/1 skip, ruff clean, mypy 19 files clean.
**SIGN-OFF: APPROVED** (no P0/P1; decoupling verified sound).

## Findings / notes
- [P2] Synthetic TTS negatives only — 0.30 provisional for in-session owner accept only; the NEG max
  (0.331 espeak-f3) already crosses 0.30; real second human unmeasured. Keep grey zone → UNKNOWN.
  Add real-second-speaker calibration before rule (a) is trusted as anti-bystander.
- [P2] Anchor embedding runs MID-UTTERANCE on the capture thread under the lock (`_pump_locked` at
  1200 ms crossing, median 140 ms / p95 327 ms) — pw-record stdout pipe (~64 KiB ≈ 341 ms) is the
  only slack; e2e used file audio (no pipe), so drops not validated. Fix: quantify `_dropped_samples`
  during a real wake turn on the Pi, or compute anchor embedding off the capture thread.
- [P3] Short (<1.2 s) follow-ups still UNKNOWN → rule (c) only (documented residual; "silent-reject
  fixed" applies only to ≥1.2 s).
- [P3] **Model-absent fail-soft restores the exact P4.5 regression**: embedder load fails → verdict
  UNKNOWN, but anchor marker still sets ever_enrolled=True/barring rule (b) → follow-ups silently
  rejected again. Fix: skip anchor marker activation when no embedding is available, and/or WARNING
  stating follow-ups will be rejected; live restart check with model moved aside.
- [P3] `main()` fail-soft embedder unit-only (no live restart).
- [P3] No live acoustic/owner-present test (injected file audio) — real transport pending.
- [P3] `_anchor_embedding_version` written never read (dead state) — remove or assert.
- [P3] Magic `1200` duplicates `MIN_VERDICT_VOICED_MS` — import shared constant + equality test.
