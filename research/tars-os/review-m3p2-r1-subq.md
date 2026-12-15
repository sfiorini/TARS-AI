# M3 P2 — round 1 review, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `90b05d7..87ebe27`. Re-verified laptop 1311/4 skipped, mypy 23, ruff clean (no Pi access).
**SIGN-OFF: APPROVED** — 2 P2, 8 P3.

## P2
- **[P2] Alias hop collapses same-name entities and can flood recall with one entity's facts.**
  resolve_alias returns every entity sharing an alias; all their active facts appended under one
  global cap with no per-entity share; fact index text uses canonical_name only (no disambiguator)
  → two Alex lines indistinguishable; one entity ≥24 facts fills cap crowding out FTS/vec. Reproduced
  two entities sharing alias "Al". Fix: disambiguator in recalled line or fact index text; per-entity
  round-robin cap; consider name-shaped aliases only.
- **[P2] Recall can wait for a whole worker batch on the shared embedder lock, exceeding the 120 ms
  consolidation gate** (matches Hydrogen P1). Fix: size worker batches to the gate or give recall
  its own session; measure worst case explicitly (recall while full batch in flight).

## P3
- Turn decay inverted outside recent-1000 window (reproduced: 1001 turns, id1 decay 1.0 vs newest 0.5);
  resolve timestamps for candidate ids only; add turn/episode decay tests.
- enqueue() reports True for a doc then lost if in-flight batch fails; ffbc846 narrows race; wait on
  counters inside batch. Fix: clear pending before processing or requeue failed; or retry tests.
- store_embedding trusts doc_id not the embedded text → stale vec on text update/rowid reuse; pass
  expected text/hash and verify inside write tx; or delete vec row on text update so scan re-embeds.
- Worker lifecycle races: start() after lock release (double start), join before started
  (RuntimeError). Start thread under lock or track starting; catch join RuntimeError.
- Pooling test cannot distinguish CLS from mean (FakeSession nonzero only CLS row → mean yields same
  direction). Make non-CLS rows nonzero distinct; assert exact CLS direction; mean mutant must fail.
- Missing tests: close(timeout)→False with in-flight embed; enqueue after request_stop → False;
  vec_search failure path in recall.
- Empty-store recall still embeds query (~17 ms) when embedder wired; 0.09 ms only with
  embedder=None. Skip vec when nothing to search / cheap count check; test with slow fake embedder.
- Queue-full drop WARNING per doc unbounded; permanently failing row rescanned every 5 s forever
  logging exception each time. Aggregate drop warning; quarantine/backoff.
- Budget is characters (~4 chars/token) not tokens; documented but plan said tokens. Accept
  explicitly in plan/decision log, or count with the loaded tokenizer.
- P2 perf evidence not in repo (measure.py/results.json Pi-only). Commit script + results in archive.
