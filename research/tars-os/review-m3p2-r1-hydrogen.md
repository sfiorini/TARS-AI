# M3 P2 — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope `90b05d7..87ebe27`. **SIGN-OFF: REJECTED** — 2 P1, 3 P2, 2 P3 (all verified).

## P1
- **[P1] session lock + batch_size=16 stalls concurrent recall() to 174–180 ms on Pi (gates violated).**
  `SnowflakeArcticEmbedder._embed_texts` holds `self._lock` across `session.run`; worker default
  batch_size=16 (~170 ms on Pi) → any concurrent recall blocks on lock. measure.py missed it: all
  500 facts embedded before recall_under_consolidation, and the writer thread did 15 sub-ms add_turn
  calls without memory_index/50 ms transactions. Evidence on Pi: batch16 median 169.9 ms; concurrent
  recall during embed_passages(16): min 141.5, median 174.0, p99 179.9 ms; with lock only around
  tokenizer and unlocked session.run: median 14.7, max 15.6 ms, no errors. Fix: lock tokenizer only
  (ORT run is thread-safe/GIL-releasing), drop default batch_size (1–4), re-measure Pi
  recall_under_consolidation with ACTIVE concurrent worker embedding and 50 ms write transactions.
- **[P1] `EmbedderWorker._pending` cleared after `_process()` drops in-flight re-enqueues; ffbc846
  race unfixed.** (a) update + enqueue(doc) while batch in _process → `_enqueue` sees doc in _pending,
  returns True no-op; _process stores old text vector; vec row exists → never re-embedded (permanently
  stale). (b) errors/embedded incremented before log.exception and before finally difference_update;
  waiters enqueuing after error_count>=1 hit _pending no-op and stall until scan_interval (60 s >
  test timeout). Reproduced with a 50 ms logging handler: enqueue returned True, embedded_count 0.
  Fix: remove popped doc_ids from _pending under lock before _process reads, or requeue-flag set.

## P2
- **[P2] Turn decay inverts after 1000 turns** — `_turn_timestamp_map` fetches recent_turns(1000);
  older turns → timestamp None → decay_weight 1.0 → outrank recent turns/facts/episodes. Also loads
  1000 full turns with text. Fix: minimal `turn_timestamps(turn_ids)`/`get_turn` in MemoryStore;
  add test.
- **[P2] `_alias_candidates` prioritizes unigrams over bigrams**, drops newest facts on cap
  (active_facts orders id ASC → cap keeps oldest, drops newest), docstring cap inconsistency
  (docstring says top_k, code uses over_fetch*top_k), repeated store lock per phrase/fact/candidate.
  Fix: bigrams before unigrams; newest-first or matched-predicate preference; align cap; consider
  batched reads.
- **[P2] `_process` embeds inactive rows** — `index_row_by_id` ignores is_active; worker embeds
  deactivated rows, writes is_active=0 vec rows (born stale), wastes ONNX, inflates embedded_count.
  Fix: skip `row is None or not row.is_active`.

## P3
- **[P3] pre-scan counter race + scan-drop conflation:** `_scans += 1` before the scan query
  (callers waiting on scan_count insert too early); scan `queue.Full` increments `dropped`.
- **[P3] missing tests:** closed-store RuntimeError for new APIs; episode/turn decay; inactive facts
  under _alias_candidates; same-alias multiple entities; corrupt/missing tokenizer.json through
  build_embedder; `directory.exists() and not is_dir()` should fail closed (regular-file path
  treated as absent).
