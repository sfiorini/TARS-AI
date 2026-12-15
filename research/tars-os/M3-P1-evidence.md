# M3 P1 — memory store/schema: evidence (2026-12-15)

Scope delivered: `src/tarsos/memory.py` in TARS-OS (commits `2529106`
dep+licence, `fda282d` store+tests, on `main` after `8d9c576`), schema v1
exactly design §7.5 + `schema_migrations`, WAL, sqlite-vec fail-soft.
No core integration, no embedder (P2–P4 untouched). `~/TARS-OS` on the
robot NOT deployed/restarted; all Pi runs in the `~/tars-os-test` scratch.

## Platform / version probes (measured, not assumed)

| Fact | Laptop (macOS arm64) | Pi 5 (aarch64) |
|---|---|---|
| Python | 3.14.3 | 3.13.5 |
| sqlite3 | 3.50.4 | 3.46.1 |
| sqlite-vec 0.1.9 wheel | installs (uv pip) | `py3-none-manylinux_2_17_aarch64` installs (pip) |
| Licence (PyPI metadata) | `MIT License, Apache License, Version 2.0` (MIT OR Apache-2.0) | same |
| Extension load path | `.venv/.../site-packages/sqlite_vec/vec0` (.dylib) | `~/tars-os-test/.venv/lib/python3.13/site-packages/sqlite_vec/vec0` |
| Bare `sqlite_vec.load(conn)` | **fails** `OperationalError: not authorized` | works |
| `enable_load_extension(True)` → load → disable | works (what the code does) | works |
| `vec_version()` | `v0.1.9` | `v0.1.9` |
| `timedatectl show -p NTPSynchronized --value` | absent (no timedatectl) → `clock_synced()` False (fail-closed) | `yes` |

## §7.5 sketch corrections (found by executing the sketch)

1. **vec0 syntax**: the design's `embedding float[384] cosine` does not
   parse in sqlite-vec 0.1.9 (`vec0 constructor error: could not parse
   vector column`). Parseable form used:
   `embedding float[384] distance_metric=cosine`. Verified on both platforms.
2. **Load**: sqlite-vec's own `load()` helper must be preceded by
   `enable_load_extension(True)` on laptop CPython 3.14 (above). The store
   enables → loads → disables, then probes `vec_version()`.
3. **vec0 rejects `INSERT OR REPLACE`** on its PK
   (`UNIQUE constraint failed`). `store_embedding` is DELETE+INSERT in one
   transaction (test-pinned by re-store after reactivation).
4. Untyped sketch columns (`episodes.started_at/ended_at`) taken as INTEGER
   epoch seconds, consistent with all §7.5 timestamps.

## Design decisions taken in P1 (flagged for R1)

- **Trigger reconciliation on open**: the vec-aware `_au`/`_ad` triggers
  reference `memory_vec`; a trigger referencing a missing table *creates*
  fine but fails when fired (`no such table`). Every open therefore
  installs the trigger variant matching that connection's vec capability
  (and creates `memory_vec` if vec loads but the DB was created
  fail-soft). A vec-created DB reopened vec-less keeps its (stale,
  ignored) vec table; FTS/base triggers work. Both directions test-pinned.
- **Entity delete application cascade**: §7.5 invariant 4 (index rows
  first, same transaction) plus `relationships`/`reminders` rows for the
  entity, which have no FK in the design DDL. Turns/episodes history is
  kept (plain-id/text references; scrubbing policy is P4's call).
- **`due_reminders()` is time-type only** and returns [] while
  `clock_synced()` is False; event/person_seen cues surface via
  `pending_reminders()` for P3 to evaluate. `mark_*` transitions guard on
  `status='pending'` (already-fired/cancelled → False).
- **`ref_table` allowed set** = `facts`, `episodes`, `turns` (P2 plan embeds
  turns); no DB CHECK added — §7.5 DDL has none, validation is in Python.
- **No extra indexes beyond §7.5** (`idx_facts_active` only); later schema
  versions can add via `schema_migrations`.
- `speaker_id`/`face_id` API accepts `bytes | str | None`, stored as BLOB
  bytes (str encoded UTF-8); rows return `bytes | None`.

## Test results (bounded runs, perl alarm)

| Suite | Laptop | Pi (scratch) |
|---|---|---|
| `tests/test_memory.py` | 30 passed | 30 passed (vec available, no skips) |
| Full suite | **1130 passed, 3 skipped** (1100 baseline + 30) | **1133 passed, 0 skipped** (1103 baseline + 30), exit 0 |
| mypy strict | clean, 20 files | — (same tree) |
| ruff | clean | — |

TDD: tests written first, verified red (`ModuleNotFoundError:
tarsos.memory`), then implemented. One bug found by the tests during
implementation: `schema_migrations` CREATE not idempotent on reopen
(fixed to `IF NOT EXISTS`; version-guard logic unchanged).

Every §7.5 schema test from the brief is present: insert-then-MATCH;
update-then-MATCH (new text only); delete removes FTS+vec (fact, index
row, entity cascade); job change invalidates old in one transaction;
two allergies + two pets coexist; two same-name people distinct (+ shared
alias across people, unique per entity); reminder survives reopen +
clock gate (injectable seam + mocked timedatectl probe incl. missing
binary/timeout → False); apostrophe/operator input does not crash;
deactivate-already-inactive never raises malformed (double deactivate,
update-while-inactive, delete-while-inactive); stale vec row without
active index row ignored (raw second-connection insert); fresh-SELECT
`is_active` on embed write; KNN slot not consumed by inactive nearest
(is_active inside the query); fail-soft vec (mocked load failure → loud
WARNING once, FTS works, vec calls return False/[]).

## Thin spots / honesty notes

- **One transient full-suite failure on the laptop** in the first full run
  after implementation (1129 passed / 1 failed); the failing test name was
  not captured (only the summary line was grepped). Two subsequent full
  laptop runs were green (1130 passed) and the Pi full run is green.
  **Unreproduced** — not seen again in any later run on either platform
  (including the R1-fixup full suites below). No claim is made that it
  was pre-existing; it remains unidentified, flagged not hidden.
- Pi sync was **additive rsync without `--delete`** (deviating from the
  AGENTS.md recipe) to avoid deleting deployed scratch-only assets
  (e.g. joe voice dir) from `~/tars-os-test`; exclusions for
  `models/sherpa-onnx-whisper-base.en` and `models/campplus-en` applied
  as required. `sqlite-vec==0.1.9` was pip-installed into the *scratch*
  venv only.
- `vec_search` stale-row semantics: an orphan vec row consumes a KNN slot
  then is dropped by the active-index join, so results may be < k. That is
  invariant 3 as written ("treated as stale by the recall query"); P2
  recall may over-fetch k to compensate.
- Hardware vs injected: everything above is injected/simulated except the
  Pi platform probes (sqlite/timedatectl/vec load in the scratch venv).
  No robot motion, no deploy, no restart.

## R1 fixup round (2026-12-15, both reviewers APPROVED P1 `fda282d` with P2/P3s)

Commits on TARS-OS `main` (tests first, commit per fix):
`24d5747` embedding validation, `e3bd6d5` vec reconciliation on open,
`3e9a2f0` fail-soft extension/DDL, `9a6be64` txn safety+pragmas,
`7a335f7` raw-vec test assertions, `4ed8650` delete_entity gating,
`3d919dd` small correctness/validation/nits.

- **Embedding validation**: zero-norm rejected on store (ValueError),
  zero-norm *query* returns [] (recall-shaped input); bytes/bytearray/
  memoryview/str rejected with **TypeError** (distinct from ValueError
  for bad numeric values; ruff TRY004, no suppressions); float32
  overflow (1e40) → ValueError at validation and at pack. `vec_search`
  skips NULL-distance rows — via a `MATERIALIZED` CTE, because vec0
  rejects a `distance` constraint inside the flattened KNN subquery
  ("Illegal WHERE constraint on distance column in a KNN query",
  measured); a Python-side None-distance skip is kept as belt-and-braces.
- **Reconciliation**: every vec-enabled open purges orphan `memory_vec`
  rows (`doc_id NOT IN memory_index` — also kills the freed-rowid
  aliasing hazard) and re-syncs `is_active` from `memory_index`.
- **Fail-soft boundary** widened to the whole vec setup: missing
  `load_extension`/`loadable_path` (AttributeError) and `memory_vec`
  DDL/reconciliation failures downgrade to FTS-only with the loud
  WARNING; base-schema failures still abort the open.
- **Transactions/pragmas**: COMMIT inside the try, rollback guarded by
  `in_transaction` (proven discriminating: an already-rolled-back txn
  surfaces the original error instead of "cannot rollback");
  `busy_timeout` before `journal_mode=WAL`. `synchronous=NORMAL`
  **accepted and documented** (module docstring + M3 plan): integrity
  survives power loss, recent commits may not; FULL-per-turn fsync on
  SD judged the worse trade, revisit for explicit writes in P3.
- **Vec-maintenance tests** now assert raw `memory_vec` state;
  mutation-verified: swapping `_TRIGGERS_VEC`→`_TRIGGERS_BASE` fails
  5 tests (previously masked by the active-index join).
- **delete_entity**: existence-gated (unknown id touches nothing);
  cross-entity `superseded_by` cleared before the FK cascade; pending
  outbox rows for the entity's facts deleted; turns history kept.
- **Small items**: `due_reminders` checks open-state before the NTP
  probe and only probes when a time reminder is actually due;
  `limit >= 1` validated (recent/unconsolidated/outbox/FTS, k for vec);
  `resolve_alias` DISTINCT (case-variant aliases no longer duplicate);
  mark/cancel False on non-pending asserted; `:memory:` store+FTS+vec
  tested; duplicate speaker_id → lowest id wins (ORDER BY id,
  documented); `add_alias` unknown entity → **KeyError**, duplicate
  → **ValueError** (documented); `_TURN_ROLES` rename; `add_turn`
  docstring corrected; THIRD-PARTY typo fixed. Transient laptop
  failure above recorded as **unreproduced**, not pre-existing.

| Suite | Laptop | Pi (scratch) |
|---|---|---|
| `tests/test_memory.py` | 53 passed | 53 passed (vec available, no skips) |
| Full suite | **1153 passed, 3 skipped** (exit 0, junit-verified) | **1156 passed, 0 skipped** (exit 0) |
| mypy strict | clean, 20 files | — (same tree) |
| ruff | clean (`ruff check .`) | — |

Nothing deployed; Pi runs in `~/tars-os-test` scratch only (model-dir
exclusions honoured). Thin spots: pragma ordering before WAL and
COMMIT-failure recovery are structural (values/behaviour pinned, the
ordering itself is code-order only); the vec-setup fail-soft catch is
a realistic-exception tuple, not blind `Exception` (ruff BLE001).
