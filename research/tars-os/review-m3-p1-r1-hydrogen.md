# M3 P1 (memory store/schema) — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope `8d9c576..fda282d`. Local: test_memory 30 passed, full 1130/3 skipped, mypy 20 files, ruff clean.
**SIGN-OFF: APPROVED** — no P0/P1; 3 P2 + 3 P3 to fix before/with P2.
Spec corrections 1–5 all ACCEPTED (update design §7.5 float[384] distance_metric=cosine; enable→load→disable
+ vec_version; DELETE+INSERT; trigger reconciliation; vec_load_detail).

## P2
- **[P2] Zero-norm / overflow / bytes embeddings pass validation** — `[0.0]*384` accepted → vec0 cosine
  distance NULL → `float(None)` TypeError in vec_search; `1e40` → OverflowError in struct.pack; bytes
  accepted as Sequence[int]. Fix: reject zero-norm + bytes/bytearray/memoryview/str; filter
  distance IS NOT NULL; wrap OverflowError → ValueError; tests.
- **[P2] Fail-soft reopen cycle leaves stale memory_vec un-reconciled** — DB created with vec opened
  vec_ok=False then reopened vec_ok=True: orphan/deactivated vec rows stay is_active=1 and consume
  KNN slots (test never reopens with vec enabled after fail-soft). Fix: on vec_ok=True open reconcile
  memory_vec vs memory_index (delete orphans, sync is_active); extend test.
- **[P2] `_try_load_vec` misses AttributeError on conn.load_extension / sqlite_vec.loadable_path()** —
  build without loadable extensions crashes instead of failing soft. Fix: move loadable_path inside try,
  catch (sqlite3.Error, OSError, AttributeError).

## P3
- `_txn()`/`_open_schema()` COMMIT outside try → failure leaves transaction open; ROLLBACK unguarded
  when auto-rolled-back. Fix: COMMIT inside try; guard rollback with in_transaction.
- delete_entity relationships/reminders + superseded-fact chains untested (cross-entity superseded
  FK would fail; consider clearing superseded_by before delete; extend test).
- Minor: busy_timeout after WAL; due_reminders calls clock_synced_fn before _ensure_open; limit<1
  validation (recent/unconsolidated/pending_outbox/fts_search); resolve_alias lacks DISTINCT;
  mark_reminder_fired/cancel_reminder False + due_reminders excludes person_seen/event tests;
  _ALIAS_ROLES naming; add_turn docstring; THIRD-PARTY:74 typo.

## Decisions adjudicated
delete_entity cascades ACCEPT; due_reminders time-only ACCEPT (add exclusion test); ref_table turns
ACCEPT; no extra indexes ACCEPT for P1 (P2 measures); stale vec slot ACCEPTABLE in P1 with reopen
sync + P2 over-fetch; clock_synced fail-closed ACCEPT (P3 must not poll with 2 s subprocess on
hot loop); licence ACCEPT; transient laptop flake noted (evidence hygiene).
