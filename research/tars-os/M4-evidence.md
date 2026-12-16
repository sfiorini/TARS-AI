# M4 — Residual hygiene: evidence

**Status:** P1 approved 2/2 (Hydrogen R1 APPROVED, subq R1 APPROVED; both P3 polish items applied by
orchestrator in the fix commit after `37107a4` — early break when limit full after class cap, test
comment). P2/P3 evidence below for reviewer 2/2 record. Deployed to `~/TARS-OS` + reboot-verified.

## P1 — consolidation re-gate + `reminders_truncated` boundary (approved 2/2)
- `5e8b644`: `_maybe_consolidate` re-checks `State.IDLE` after the threaded backlog fetch;
  `test_consolidation_tap_during_backlog_fetch_defers` red on `7651864` (`assert True is False`,
  consolidation ran mid-turn), green now (no `run_consolidation` call, `_consolidating` False).
- `e7c426d` + `37107a4`: `_search_payload` fetches 500+1 per class, reports `reminders_truncated`
  only on a row actually missed; self-caught intermediate regression (class-cap break suppressing
  later-class hits) fixed with guard test `test_search_reminders_later_class_hit_despite_earlier_cap`
  (passes on parent too — semantics preservation, stated).
- Orchestrator polish after approval: early break when `stopped or (reminders_truncated and
  len(reminder_hits) >= limit)`; corrected the test comment (test core had no background loop spawned
  — `_memory_store` was None at `start()`).
- Suites at P1 close: laptop **1560 passed / 4 skipped**, Pi **1562 passed / 2 skipped** (final tree `037ef80`: laptop 1560/4 skipped, Pi 1562/2 skipped re-verified), mypy strict 27 files, ruff clean, no default-path DB.
- **Deferred residual (subq P3, inferred, non-blocking):** `run_consolidation` takes its own backlog
  snapshot at thread start; a Tap in the event-loop yield just before that snapshot could start a
  turn while the run proceeds (`_consolidating` is single-flight only). Harm requires the new turn to
  persist its user row before that snapshot (Tap → ATTENDING → transcription → THINKING →
  `_persist_turn_row`), far longer than the snapshot delay; a turn starting after the snapshot isn't
  part of that run. Recorded here and in STATE §7; no code change for M4.

## P2 — Pi measurements + deferred-schema decision record
### Deployed `tars-core` memory-stack memory vs `MemoryMax=1G`
- Unit `MemoryMax=1073741824` bytes = **1,048,576 KiB (1,024 MiB)** (`systemctl --user show tars-core
  -p MemoryMax`). `VmRSS`/`VmHWM`/`VmPeak` read from `/proc/<MainPID>/status` (parsed directly; the
  verbatim post-reboot sample is archived below).
- **Observation 1 — during P2 measurement (live core PID 95923, `memory wired … worker=True`, a
  throwaway indexed fact inserted and embedded by the live worker within 5 s, then deleted; probe
  cleaned, `index_row` None).** Parsed raw values (`/proc/95923/status`): before warm
  `{'VmRSS': 246304, 'VmHWM': 246304}` kB; warm (after embed) `{'VmRSS': 246304, 'VmHWM': 246304}`
  kB; the 5 s embed did not raise the high-water mark (embedder session loads eagerly at startup,
  `embedder.py` + `core.py`). Headroom: 1,048,576 − 246,304 = **802,272 KiB = 783.5 MiB** =
  **76.5 %** of the limit (≈77 % rounded).
- **Observation 2 — verbatim post-reboot sample** (captured during the M4 P2/P3 evidence correction;
  `TotalMemory` on the Pi is 8 GB; `tars-core` was restarted by the deploy/reboot since PID 95923):
  ```text
  $ ssh stefano@192.168.254.156 'pid=$(systemctl --user show tars-core -p MainPID --value); echo "MainPID=$pid"; grep -E "^(Name|VmPeak|VmSize|VmRSS|VmHWM):" /proc/$pid/status; systemctl --user show tars-core -p MemoryMax,MemoryAccounting,MemoryCurrent,MemoryPeak; cat /proc/$pid/cgroup | head -2'
  MainPID=1242
  Name:    python
  VmPeak:  1000880 kB
  VmSize:  1000736 kB
  VmHWM:    242752 kB
  VmRSS:    242752 kB
  --- systemctl
  MemoryCurrent=[not set]
  MemoryPeak=[not set]
  MemoryAccounting=yes
  MemoryMax=1073741824
  --- systemd cgroup
  0::/user.slice/user-1000.slice/user@1000.service/app.slice/tars-core.service
  ```
  Post-reboot VmRSS = VmHWM = **242,752 kB (237.1 MiB)**; VmPeak 1,000,880 kB (virtual).
  Headroom vs limit: 1,048,576 − 242,752 = **805,824 KiB = 786.9 MiB = 76.8 %**.
- **Scope / qualification (reviewers' correction):** these are **point-in-time process `VmHWM`
  observations** after startup + a single-fact worker embed — the plan's full warm-up (`one recall +
  consolidation`) was NOT exercised in the live core (recall runs per turn in a worker thread;
  consolidation is scheduled); batch-4 long-text embeddings, a 500-turn consolidation backlog + LLM
  proposer, and sustained load are not bounded by this snapshot. `MemoryMax` enforces the **cgroup**
  `memory.current` (incl. page cache/kernel charged to the unit), not solely `VmRSS`; on this setup
  `systemctl --user show` reports `MemoryCurrent`/`MemoryPeak` as `[not set]` even with
  `MemoryAccounting=yes`, so no cgroup peak reading was obtainable that way. Sustained-load ceiling
  remains tracked as **M6 L6** and re-checked in the **M10** 24 h soak.
### API payload latency on the Pi (scratch venv, `:memory:` store, 100 entities × 50 facts)
- Script + both raw JSONs archived: `m4_api_latency.py`, `m4_api_latency_results.json` (Pi, final
  portable-script re-run), `m4_api_latency_results_laptop.json` (laptop, same script, `TARS_SRC`
  override); robot copies under `~/tars-spike/m4/`. The portable script only changes how `sys.path`
  is resolved.
- **Pi (re-run, `~/tars-os-test` venv):** seeding 5,000 facts 328.6 ms;
  `_entities_payload(limit=500)` → median **55.244 ms**, p95 **59.688 ms** (100 entities returned);
  `_facts_payload(entity 1, active_only=False, limit=500)` → median **0.963 ms**, p95 **0.998 ms**
  (50 rows). **Laptop** (same script): entities median 18.416 / p95 21.59 ms; facts 0.335/0.347 ms;
  seed 105.1 ms ⇒ Pi ≈ 3.0× slower than laptop. (The first Pi run gave 56.684/68.352 ms; the value
  moved slightly between runs — both recorded in the archive history; ratio vs laptop ~3.0–3.3×.)
- **Methodology / scope caveats (reviewers' correction):** n = 20 iterations per payload, **no
  warm-up**, p95 = `sorted(xs)[int(0.95*n)-1]` = index 18 (the 19th of 20 samples — coarse tail, not
  a true 95th percentile); calls the Python payload helpers directly against an in-memory store
  (no disk WAL, no FastAPI HTTP/JSON serialization), idle-only (no embedder-worker/store-lock
  contention from production `to_thread` calls); 100 entities seeded so the reachable `limit=500`
  worst case is unmeasured; `/api/memory/search` was **not** benchmarked. Conclusion stands:
  acceptable for a non-voice operator page at owner scale (far smaller than 100 entities × 50
  facts), no code change; the ~57 ms hold of `store._lock` on the 5,000-active-fact stress load is
  noted.
### Freed-rowid aliasing decision (deferred, documented)
- **Decision: stay deferred; no schema change in M4.** `memory_index.id` is `INTEGER PRIMARY KEY`
  without AUTOINCREMENT; `memory_vec` carries `doc_id` and `is_active` but no provenance. A freed
  rowid reused after an index-row delete while `sqlite-vec` is unavailable can alias a stale vec row
  when the rowid is reused by a new active `memory_index` row during the vec-less interval (SQLite
  reuses an INTEGER PRIMARY KEY only on max-rowid deletion or 64-bit wraparound).
- **What the implemented mitigations do (precise):** recall over-fetches
  (`over_fetch: int = 3`, `k_inner = over_fetch * top_k`) and joins `memory_index` with
  `is_active = 1`, which **absorbs orphan/inactive KNN slots** and preserves `top_k` active hits —
  it does **not** by itself catch an already-aliased active row. The async-worker reuse window is
  closed by `store_embedding(..., expected_text=...)` verifying the text inside the write transaction
  plus the fresh `is_active` read; reconcile-on-open purges un-reused orphans when vec is enabled.
- Leaving only the vec-less max-rowid delete + reuse path deferred. **Revisit trigger: a concrete
  wrong hit reproduced locally** (then schema v2 candidate: AUTOINCREMENT or provenance column).
- Recorded in `docs/STATE.md` §7 and the archive decision log `DECISIONS.md` (M4 P2 record).

## P3 — Reboot verification with a pending reminder
- Seeded `m4 reboot probe` pending reminder (due +24 h) on the deployed DB
  (`~/.local/state/tars/memory.db`), `boot_generation` before `36-3fe0daf0434b42f9ac9f32e922958a97`
  (`seeded reminder 1`).
- `ssh … 'sudo -S -p "" reboot'` (sudo password from the saved `request_secret` file) returned rc=0;
  SSH back ~30 s later; `uptime -p` 0 minutes.
- After boot, raw/captured values: `systemctl --user is-active tars-core tars-audio tars-tts
  tars-doctor.timer` → all `active`; `systemctl --user show tars-core -p ActiveState,SubState,NRestarts`
  → `ActiveState=active`, `SubState=running`, `NRestarts=0` (services; `tars-doctor.timer` has no
  restart semantics); doctor in service context **9/9 PASS** (temp 69.2 °C, below 85 °C); log
  `memory wired: store=MemoryStore embedder=SnowflakeArcticEmbedder worker=True`, `boot_generation
  37-3fbb475922724659af257a0c82f7ee78`; state file `boot_generation after:
  37-3fbb475922724659af257a0c82f7ee78 state: IDLE`; reminders after reboot:
  `[(1, 'm4 reboot probe', 'pending', None)]`; then deleted → `cleaned: []`.
- **Qualification (reviewers' correction):** the probe was due **+24 h**, so this run verifies
  **persistence across reboot and no spurious boot-fire for a future reminder**, and the single
  reboot was not repeated. It does **not** exercise pre-NTP `clock_synced()` gating or
  due-during-reboot catch-up: `due_reminders()` filters `due_at <= now` before calling
  `clock_synced_fn()`, so with +24 h the NTP check was never reached. Those paths rest on
  `tests/test_memory.py` unit guards and M3 P1's NTP gate; the passive soak/due-crossing check is
  M5/M10 work. A `timedatectl show -p NTPSynchronized` readout captured during the evidence
  correction after boot returned `NTPSynchronized=yes` (not immediately post-boot).
- **Stray-DB check:** the deployed state dir holds the intended `~/.local/state/tars/memory.db` plus
  its `-shm`/`-wal` (expected while `tars-core` runs); the probe reminder was deleted. No other
  stray/default DB was created (`ls -la ~/.local/state/tars/memory.db*` = the three expected files);
  the test suites leave none (asserted by `tests/test_core_logging.py::
  test_main_start_creates_no_default_state_memory_db`, added in `50890ff` as M3 P3 r1 Fix 11);
  the scratch latency script uses `:memory:`.
