# M3 P2 — round 2 delta, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `87ebe27..bd8ab6a`. Re-verified 1338/4 skipped, mypy 23, ruff clean (one unrelated
`test_audio_bus_integration` flake on first full run, passed standalone + rerun).
**SIGN-OFF: APPROVED** — all round-1 findings FIXED (reds reproduced in scratch worktree), 2 new P3.
- Note: `test_worker_error_then_reenqueue_completes_promptly` passes on base too (non-discriminating);
  mechanism structural.
- New P3s: (1) wrong-dim recall test bypassed (same as Hydrogen) → fixed `48f07e9`;
  (2) `test_build_embedder_corrupt_tokenizer_raises` raised on model.onnx hash first, never reached
  tokenizer.json → fixed `48f07e9` (monkeypatch model hash; asserts error names tokenizer.json).
