# M3 — Memory milestone: closure evidence

**Status: CLOSED.** Packages P1 (`M3-P1-evidence.md`), P2 (`M3-P2-evidence.md`), P3
(`M3-P3-evidence.md`), P4 (`M3-P4-evidence.md`) each approved 2/2 and deployed. Latest deployed
commit `6e28e28`; doctor 9/9; suites laptop 1553/4 skipped, Pi 1555/2 skipped, mypy strict 27 files,
ruff clean.

## Design §17 M3 exit criteria — where each is proven
| Criterion | Evidence |
|---|---|
| Person across restart | P3 live harness: recall after core restart on same DB appears in LLM prompt (`recall_after_restart_in_prompt: true`); P4 live: pending reminder survives real `tars-core` restart. |
| Job change invalidates old | P3 live harness: `job_change_invalidates_old: true` (local consolidation supersede). |
| Two allergies + two pets coexist | P1 store tests (`test_memory.py` invariants); multi-valued facts per entity. |
| Same-name people distinct | P1 entity disambiguator tests; P2 alias-hop tests (`test_alias_hop_same_name_entities_are_distinguishable`) with disambiguator in index text + round-robin alias cap. |
| Reminder survives reboot + `clock_synced()` | P1 reopen tests + `clock_synced` guard tests; P3 reminder poller NTP-gated, `claim_reminder` atomic, fired-once; live restart persistence in P4 walkthrough. A full power reboot with a pending reminder was not repeated (service restart verified live; reboot-verify was M2). |
| Insert-then-MATCH and update-then-MATCH pass | P1 `test_memory.py` FTS invariants. |
| Recall budget p99 ≤50 ms idle (≤120 ms under consolidation) | P2 Pi measurements: p99 19.05 ms idle (n=200), 72.9 ms while a full worker batch in flight (n=534), 75.5 ms under worker + ≤50 ms-paced index writes (n=579, max 88.15), empty+embedder 0.43 ms. Committed script/results `m3p2_measure.py` / `m3p2-results.json`. |
| Memory UI shows/edits/deletes | P4 live operator walkthrough in a real browser over SSH tunnel on the deployed Pi: load, search, edit reminder, delete fact, delete reminder; unauthenticated read 401. |

## Open decisions (resolved)
1. Reminder delivery: `ReminderFired` reducer event + `SpeakReminder` effect, dedicated reminder TTS
   identity/fence on the tts control channel (P3).
2. Embedder backend: `onnxruntime` direct, snowflake-arctic-embed-xs fp32 ONNX, CLS pooling, query
   prefix, `tokenizers==0.22.1` (P2).
3. sqlite-vec licence: MIT OR Apache-2.0 (P1), pinned 0.1.9; must be installed in the deployed venv.
4. Consolidation triggers: ≥10 min idle and/or 03:00 local, env-driven, local rules always, LLM
   proposals optional (non-stub providers) (P3).
Plus P2 decision: recall budget is characters (default 1200 ≈ 300 tokens), documented accepted
deviation.

## Honest residuals (non-blocking, recorded)
- Voice-path end-to-end demonstrations not done: P3's live harness uses an in-process fake TTS channel
  for reminder speech (real `TtsReplyPlayer` reminder delivery is covered by paced-backend unit tests);
  no live microphone session exercised "remember …"/"remind me …" through STT→gate→LLM→TTS.
- P3 consolidation scheduler: ms-scale check-then-fetch window before the threaded backlog fetch is
  not re-gated.
- P3 reminder delivery at-most-once (crash between mark-fired and TTS send loses that spoken
  reminder; never-spoken rollback handles rejections).
- P2: embedder session RSS Δ≈176 MB; total tars-core RSS with worker not re-measured against the
  `MemoryMax=1G` unit headroom (open item for the M7 soak).
- P4: node-executed page-helper tests skip on the Pi (laptop-only execution); `reminders_truncated`
  is conservative at the boundary; entity payloads do per-entity single-lock query (not N+1, latency
  measured on laptop only).
- Owner-present gates remain owed for D18 (always-on wake attempts/confusers/negative soak); not M3.
