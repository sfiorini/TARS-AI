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
- Suites at P1 close: laptop **1560 passed / 4 skipped**, Pi **1562 passed / 2 skipped** (after
  orchestrator polish: re-verified laptop full 1560/4; Pi 1562/2 before the 2-line polish — see
  commit/verify log), mypy strict 27 files, ruff clean, no default-path DB.
- **Deferred residual (subq P3, inferred, non-blocking):** `run_consolidation` takes its own backlog
  snapshot at thread start; a Tap in the event-loop yield just before that snapshot could start a
  turn while the run proceeds (`_consolidating` is single-flight only). Harm requires the new turn to
  persist its user row before that snapshot (Tap → ATTENDING → transcription → THINKING →
  `_persist_turn_row`), far longer than the snapshot delay; a turn starting after the snapshot isn't
  part of that run. Recorded here and in STATE §7; no code change for M4.

## P2 — Pi measurements + deferred-schema decision record
### Deployed `tars-core` memory-stack memory vs `MemoryMax=1G`
- Unit `MemoryMax=1073741824` (1 GiB); `/proc/<MainPID>/status` on the deployed core after warm-up
  (core started with `memory wired: store=MemoryStore embedder=SnowflakeArcticEmbedder worker=True`,
  a throwaway indexed fact inserted and embedded by the live worker within 5 s, then deleted; probe
  cleaned, `index_row` None):
  - **VmRSS = 246,304 kB (240.5 MiB); VmHWM = 246,304 kB** (before warm 246,304 kB; the 5 s probe
    embedding did not raise the high-water mark — the embedder session is loaded at startup).
  - Headroom vs `MemoryMax=1G`: **~77%** (limit 1,048,576 KiB; ~802 MiB headroom). Peak stays well
    inside the limit for the memory stack (embedder session + worker + store + core).
  - Measurement script/commands were ad-hoc over ssh against the deployed live DB with a cleaned
    throwaway probe; raw output recorded in this evidence.
### API payload latency on the Pi (scratch venv, `:memory:` store, 100 entities × 50 facts)
- Script + raw JSON: `research/tars-os/m4_api_latency.py`, `m4_api_latency_results.json`
  (`~/tars-spike/m4/results.json` on the robot). Seeding 5,000 facts took 340 ms.
  - `_entities_payload(limit=500)` → median **56.684 ms**, p95 **68.352 ms** (100 entities returned;
    laptop baseline was 17.4 ms — the Pi is ~3.3× slower, still acceptable for an operator page that
    renders 100 entities; owner scale is far smaller).
  - `_facts_payload(entity 1, active_only=False, limit=500)` → median **0.989 ms**, p95 1.037 ms
    (50 rows returned). No finding requiring a code change; recorded.
### Freed-rowid aliasing decision (deferred, documented)
- **Decision: stay deferred; no schema change in M4.** `memory_index.id` is `INTEGER PRIMARY KEY`
  without AUTOINCREMENT; `memory_vec` carries `doc_id` and `is_active` but no provenance hash. A
  freed rowid reused after an index-row delete while `sqlite-vec` is unavailable can alias a stale
  vec row. P2 recall over-fetches (`k_inner = over_fetch × k`) and filters to active
  `memory_index` rows, and `store_embedding` re-reads `is_active` fresh; the residual requires a
  vec-less interval plus rowid reuse plus a stale vec row surviving reconcile. Revisit trigger: a
  concrete wrong hit reproduced locally (schema v2 candidate: AUTOINCREMENT or provenance column).

## P3 — Reboot verification with a pending reminder
- Seeded `m4 reboot probe` pending reminder (due +24 h) on the deployed DB
  (`~/.local/state/tars/memory.db`), `boot_generation` before `36-3fe0daf0434b42f9ac9f32e922958a97`.
- `sudo reboot` (sudo password via the saved `request_secret` file). SSH back ~30 s later;
  `uptime -p` 0 minutes; all units active: `tars-core`, `tars-audio`, `tars-tts`,
  `tars-doctor.timer`; `NRestarts=0`, `ActiveState=active`.
- After boot: doctor in service context **9/9 PASS** (temp 69.2 °C, below 85 °C); log
  `memory wired: store=MemoryStore embedder=SnowflakeArcticEmbedder worker=True`;
  `boot_generation` after = `37-3fbb475922724659af257a0c82f7ee78`, state file `state=IDLE`.
- **Pending reminder after reboot: `(1, 'm4 reboot probe', 'pending', fired_at None)`** — survived
  the reboot and did not fire early; then deleted from the store (`cleaned: []`).
