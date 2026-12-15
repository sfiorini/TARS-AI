# M3 P2 — round 2 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `87ebe27..bd8ab6a` + committed artifacts `d18`-style (`m3p2_measure.py`/`m3p2-results.json`).
**SIGN-OFF: APPROVED** — all round-1 findings FIXED (red tests reproduced on `87ebe27`), 1 new P3.
- Measurement judged genuine: script uses default batch 4, tracking embedder, writer 1,170 facts in
  234 ≤50 ms-paced chunks (max 84.37 ms), worker embedded 885 facts during 579 recalls; reproduces
  idle 19.05 p99, in-flight 72.9 p99 / 88.15 max, empty-with-embedder p99 0.43 / query calls Δ=0.
  Caveats: was_inflight sampled once before recall; writer uses 5 individual add_fact txns per chunk.
- New P3: `test_fts_only_when_embedder_returns_wrong_dim` (and line 484) silently bypassed by Fix 8's
  has_embeddings() guard (no vec row seeded → `query_calls == []`). Fixed orchestrator `48f07e9`.
