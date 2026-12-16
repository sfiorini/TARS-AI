# M2 P4.5 (speaker verification) — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope `e1387b9..4e785dc`. Local: 993/3 skipped, mypy 19 files, ruff clean.
**SIGN-OFF: REJECTED** — 1 P1, 3 P2, 1 P3.

## Findings
- **[P1] `_anchor_capture_turn` stays armed across THINKING/SPEAKING/FOLLOW_UP** — short Turn 1
  (<1200 ms voiced) + post-turn audio/bleed (THINKING speech, SPEAKING echo bursts, FOLLOW_UP)
  pushes voiced_ms past 1200 → `_maybe_anchor_set_locked` embeds `[short T1 + bleed/bystander]` as
  the anchor and emits AnchorSet (accepted in any state; w.anchor_capture_turn_id never cleared in
  `_decide`) → poisoned anchor, ever_enrolled=True bars rule (b). Fix: clear
  `_anchor_capture_turn` on StartThinking (matching turn) and EnterFollowUp; regression test
  (<1200 ms T1 → StartThinking → voiced audio during THINKING/SPEAKING crosses 1200 → no AnchorSet).
  (Future reducer defence-in-depth: clear w.anchor_capture_turn_id in _decide.)
- **[P2] Zero-norm embeddings become confident MISMATCH veto** — cosine_similarity docstring claims
  0.0 is grey zone; 0.0 ≤ MISMATCH_THRESHOLD(0.10) → (MISMATCH, True). verdict_against_anchor is
  public; `_embed_anchor_locked` checks size/isfinite not norm==0. Fix: guard zero-norm → UNKNOWN
  (or ValueError); fix docstring; tests.
- **[P2] main() fail-soft speaker embedder load NOT unit-verified** (claim in prompt wrong) —
  test_audio_process has fail-soft for whisper/wake only; `_main_env()` doesn't unset
  TARS_SPK_MODEL_DIR/TARS_MODELS_DIR (ambient weights loaded); untested grey-zone via controller,
  GATING→LISTENING resumption crossing 1200, Turn-2 re-enrol failure clearing T1 embedding,
  RestartAudio/fault clearing `_anchor_embedding`, bus follow-up with slow STT proving GateResult
  beats GATE_DEADLINE_MS.
- **[P2] MemoryMax=1G headroom unresolved (951 MB ru_maxrss after Run B, 73 MB margin)** — unclear
  if second model set or retained per turn; evidence lacks reproducible scripts/commands/env (D9);
  CAM++ ≤341 ms only on 1.2–6 s clips, not 15 s EOT cap (pipe buffer ~64 KB @48 kHz f32 ≈341 ms).
  Fix: record scripts/commands; measure VmRSS/VmHWM over ≥10 turns incl. one 15 s utterance in ONE
  AudioController with MALLOC_ARENA_MAX=2.
- **[P3] hygiene:** service comment omits TARS_SPK_MODEL_DIR/TARS_MODELS_DIR; write-only
  `_anchor_embedding_version`; isinstance(dim,int) accepts bool; loose turn assertion test:479.

## Deviations
Synthetic negatives only: conditional accept for single-owner baseline (second human unmeasured).
Short <1.2s follow-ups UNKNOWN/rule-c: accept (P1 breaks the complementary short-T1 case).
Embed under _lock: conditional accept (need 15 s EOT-cap check; note anchor embed also runs on
capture thread inside pump at 1200 ms crossing ~115 ms). "main() fail-soft unit-verified": REJECT
claim. No live acoustic test yet: conditional accept for P4.5, mandatory before M2 closure/P6.
