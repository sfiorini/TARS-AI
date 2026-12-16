# M2 P4.5 — round 2 delta, pi/opencode-go/subq-savant-1.4-free (thinking max) — fallback reviewer

Scope `563046b..4e218a1`, pinned in a worktree. Local: 1044/3 skipped, mypy 19 files, ruff clean.
**SIGN-OFF: APPROVED** — all round-1 findings FIXED (reverted-branch red evidence for the P1 and
zero-norm; off-thread anchor embed; model-absent; coverage; measurements; hygiene).

## New defects (both already fixed at HEAD in e8c29a9 / 13a190a, outside its scope)
- [P2] Condition wait yields `_lock` mid-`_on_start_transcription`; post-shutdown STT work —
  reproduced: shutdown returns, then the blocked handler queues a job, restarts the worker and
  produces a full STT result after shutdown. Torn-GateResult half narrower than stated (latent;
  `serve_audio` serializes effects) but produced `GateResult(session_id=None, voiced_ms=1376)`.
- [P3] `_ANCHOR_EMBED_WAIT_S=2.0` > GATE_DEADLINE_MS (1200) — recreates the INAPPLICABLE_CLOSED
  drop and blocks the single receiver loop.
- [P3] Evidence arithmetic: margin is 288 MB (28 %) at 735.6 MB VmHWM (1G = 1024 MiB, not 1000 MB);
  "1.5 s pre-roll + 15 s = 16.5 s > cap" is wrong (16.5 s equals the 264000-sample cap; the
  observed drop=16000 comes from 1 s extra silence pumped before StartTranscription).
- [P3] Misleading duplicate warning on anchor-embed exception (second message says
  "invalid/zero-norm" when the cause was an exception).
