# M3 P3 — memory core integration: evidence

**Closed:** approved 2/2 after R3 (Hydrogen APPROVED R3; subq APPROVED R3). R1: both REJECTED (P0
reminder rejected by TtsReplyPlayer fence; poller IDLE race; `consolidation_due(last_run=None)` boot
fire; `parse_remind` punctuation; consolidation temporal/regex bugs overwriting/reverting facts;
LLM proposer entity-less/unseen-turns/ungrounded; plus P2/P3s). R2: both REJECTED on a new P0/P1
introduced by Fix 1 — `_finish_reminder` passed a lock-acquiring predicate into `_wait_audible_tail`
(which holds the non-reentrant player lock) → self-deadlock on the first reminder with a real
paced backend (`PwPlayBackend` default); fakes returned `audible_end() -> None` and masked it. R2
fixes `d66b3d7` (lock-free `_matches_reminder_locked` + 3 paced-backend tests), `21ff9c0` (grounding
enforced regardless of existing), `adc1b05` (delimiter strip to fixpoint). R3 both APPROVED, all reds
reproduced against parent, no new defects.

**Commits:** `d993be3` (ReminderFired/SpeakReminder), `33c9113` (memory_rules), `1ce78dc`
(consolidation), `f5d9d8c` (core wiring), `d60b126` (harness+docs); R1 fixes `d9119d1..e7552bb` (11);
R2 fixes `d66b3d7..adc1b05` (3); docs `9e41993`. **Deployed `adc1b05`** (+ `sqlite-vec==0.1.9`
installed in `~/TARS-OS/.venv` — deploy log `memory wired … embedder=SnowflakeArcticEmbedder
worker=True`; doctor 9/9).

## Decision (open decision 1)
Reminder delivery = reducer-owned `ReminderFired` event (core-owned, boot-fenced, any-state handler →
`SpeakReminder` effect, no state move), spoken on the tts control channel with a dedicated reminder
identity (`reminder_id` + per-boot `reminder_seq`) and a separate seq-monotonic player fence;
`ReminderFirstFrame/ReminderDone/ReminderFailed` events; optional wire keys documented in
`docs/tts-channel.md`; `REPLAY_VERSION` stays 3 (no World change).

## Measurements / tests
- Turn write median 0.22 ms laptop / 0.12 ms Pi (budget 5 ms); live harness median 0.088 ms.
- Pi live harness (`scripts/m3p3_live_check.py --db /tmp/m3p3-live.db --llm --reminder-seconds 120`,
  real OmniRoute LLM + real embedder, deployed venv) = **PASS**:
  `remember_job_turn true`, `remember_birthday_turn true`, `job_change_invalidates_old true`,
  `reminder_fired_once true`, `recall_after_restart_in_prompt true`, `turns_row_per_turn true`,
  `consolidation_turns 6`, `turn_write_median_ms 0.088`, `recall_ms_last 14.07`.
- Suites at close: laptop 1449 passed / 4 skipped; Pi 1453 passed; mypy strict 25 files; ruff clean;
  no default-path memory DB left by the suite.
- Not verified live: the harness uses an in-process fake tts channel for reminder speech; real
  TtsReplyPlayer reminder delivery is covered by unit tests (paced backend), not yet by a live
  voice/TTS demonstration.
