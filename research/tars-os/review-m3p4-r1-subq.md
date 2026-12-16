# M3 P4 — round 1 review, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `9e41993..6467e60`. Verified laptop 1524/4 skipped, mypy 27, ruff clean. **SIGN-OFF: REJECTED**
— 1 P1, 3 P2, 5 P3.

- **[P1] /memory page GETs 403 in a real browser: no Origin on same-origin GET** (= Hydrogen P0).
  Reproduced app-level: GET /api/memory/entities with token but no Origin → 403 "cross-origin mutation
  refused". Mutations (DELETE/PATCH) do carry Origin. Fix: Origin only for mutating methods, bearer
  token on reads. Update auth matrix + docs sentence.
- **[P2] due_at >= 2**63 → OverflowError → 500** (= Hydrogen P1); bound le=2**63-1 / map OverflowError.
- **[P2] DELETE /api/memory/facts/{id} leaves pending sync_outbox upsert (ghost sync)** — `delete_fact`
  doesn't remove outbox rows like `delete_entity` does. Reproduced. Delete outbox rows in txn; assert.
- **[P2] PATCH succeeds while poller fires pre-edit snapshot** (snapshot → mark by id+status only →
  stale text at old time). Claim returning row (UPDATE … RETURNING) and speak returned text.
- **[P3] N+1 payloads and slicing after loading everything** (per entity 2 queries + full history
  materialised; per fact index_row; load all then [:limit]). Batch/single-lock; measure.
- **[P3] Reminder search substring ("cat" matches "category") + silent 500-row cap ordered by due_at**
  → old fired rows hide pending; no truncation signal. Word tokens; pending/newest first or paginate.
- **[P3] Test gaps:** page escaping never exercised with hostile payload; auth matrix asserts only some
  rows untouched; entity cascade vec not asserted.
- **[P3] `GET /memory` framable** (no X-Frame-Options / frame-ancestors): clickjacking of destructive
  buttons + token field. Send X-Frame-Options: DENY or CSP frame-ancestors 'none'.
