# M3 P2 — embedder worker + recall pipeline: evidence

**Closed:** approved 2/2 (Hydrogen REJECTED R1 → APPROVED R2; subq APPROVED R1 → APPROVED R2).
**Commits:** `3d723d4` (embedder), `20ea8b0` (worker + 2 MemoryStore gaps), `9313878` (recall),
`ffbc846` (de-flake), `cec006a` (docs), `87ebe27` (refactor); R1 fixes `77ebb82..bd8ab6a` (10);
test-only P3 fixes `48f07e9`; docs/STATE `14d2d25`. **Deployed** `48f07e9` (see below).

## Round 1 outcome
- Hydrogen REJECTED: 2 P1 + 3 P2 + 2 P3; subq APPROVED: 2 P2 + 8 P3.
- **P1a embedder lock contention:** lock held across `session.run` + worker default batch 16 (~170 ms
  on Pi) stalled concurrent recall to median 174 ms / p99 180 ms (gates violated); `measure.py` had
  embedded everything before the concurrent phase and its writer never wrote index rows. Fix:
  tokenizer-only lock, unlocked `session.run`, batch default 4 (`77ebb82`).
- **P1b worker pending race:** `_pending` cleared after `_process` dropped in-flight re-enqueues and
  retries; `ffbc846` race unfixed; `store_embedding` trusted doc_id not the embedded text. Fix:
  `_pending→_inflight` before processing + `_requeue` drain, counters after logging, `expected_text`
  verified in the write txn, text change deletes stale vec row in the same txn (`208f65e`).
- **P2:** turn decay inverted past 1000 turns → `turn_timestamps()` for candidate turns only
  (`dca2548`); alias hop: bigrams first, disambiguator in fact text, per-entity round-robin cap
  newest-first, batched reads (`1d3c433`); worker embeds inactive rows → skip (`e3d65a8`).
- **P3s:** scan counter after submission + caller/scan drop counter split, ffbc846 timeout hacks
  removed (`f65f6e4`); non-dir `build_embedder` fail-closed, CLS-vs-mean pooling test now
  discriminating, start/close lifecycle, closed-store/vec-failure tests (`d68a841`); empty-store
  query embed skipped via `has_embeddings()` (`a90f85f`); per-doc backoff/quarantine + aggregated
  scan warning (`d0f05a4`); character budget recorded as accepted deviation (`bd8ab6a`).

## Final Pi measurement (`m3p2_measure.py` / `m3p2-results.json`, model sha verified)
Default worker batch 4; writer added 1,170 facts in 234 ≤50 ms-paced 5-fact chunks (max chunk
84.4 ms incl. lock waits) while the worker embedded 885 facts and 579 recalls ran.

| Phase | n | median | p99 | max | Gate |
|---|---|---|---|---|---|
| Recall idle | 200 | 15.94 ms | **19.05 ms** | 20.47 | ≤50 ✅ |
| Under worker + consolidation | 579 | 18.53 ms | **75.5 ms** | 88.15 | ≤120 ✅ |
| While a full batch in flight | 534 | 18.49 ms | **72.9 ms** | **88.15** | ≤120 ✅ |
| Empty store + embedder wired | 50 | 0.07 ms | 0.43 ms | — (query embeds Δ=0) | — |

Warm query embed median 16.98 ms; FTS-only recall p99 0.34 ms; embedder session RSS Δ≈176 MB;
session load 0.286 s. In-flight p99 exceeds idle due to CPU + SQLite lock contention from the
writer/worker, not the embedder lock (median 18.5 vs 15.9 ms).

## Model
snowflake-arctic-embed-xs fp32 ONNX, rev `d8c86521…`, Apache-2.0; `model.onnx` sha256 `cf2698d3…`,
`tokenizer.json` `91f1def9…` (manifest `models/arctic-embed-xs.sha256`, NOT committed); CLS pooling,
L2-normalised, 384-dim; query prefix `"Represent this sentence for searching relevant passages: "`
(queries only) — the model card corrected the task sketch's `query: `. `tokenizers==0.22.1`
(Apache-2.0). Absent dir → FTS-only + WARNING; present-but-corrupt → raises.

## Deploy (2026-12-15)
`48f07e9` to `~/TARS-OS`; model copied to `~/TARS-OS/models/arctic-embed-xs` (sha256sum OK);
`tokenizers==0.22.1` installed; smoke `build_embedder()` → dim 384, norm 1.0; services restarted
active; doctor 9/9 PASS. Not wired into core (M3 P3).

## Suites
Laptop 1338 passed / 4 skipped; Pi scratch 1342 passed; mypy strict 23 files; ruff clean.
