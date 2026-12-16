# M2 P4.5 — round 2 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `563046b..4e218a1` (6 fixes). Local: 1044/3 skipped, focused 101 passed, mypy 19 files, ruff clean.
All round-1 findings FIXED. **SIGN-OFF: APPROVED** — with 2 new defects introduced by the fixes:

- **[P2] Condition.wait() in `_speaker_verdict_locked` yields `_lock` mid-`_on_start_transcription`** —
  torn GateResult fields (voiced_ms/samples before wait; session/epoch/boot/smart_turn_done/anchor
  fields after) + post-shutdown/post-fault STT start (`_ensure_stt_worker_locked` clears `_stt_stop`
  and starts a thread after `shutdown()` returned). Fix: snapshot those fields before the wait;
  re-check `_shutting_down`/`_faulted` after `_gate_result_locked` before bumping `_stt_gen`,
  queueing `_SttJob`, `_ensure_stt_worker_locked`.
- **[P3] `_ANCHOR_EMBED_WAIT_S = 2.0` exceeds GATE_DEADLINE_MS (1200) and ATTENDING_MS (1500)** while
  blocking `serve_audio.receiver()` and delaying STT enqueue. Fix: enqueue STT before waiting, or
  lower wait to ≤0.5 s.

Thin spots confirmed: verdict-embed pipe risk on >10 s (819.8 ms vs 341 ms budget) computed, real-pipe
test needed before deploy; 736 MB plateau thin; 0.30 provisional; Fix-6 injected audio.
