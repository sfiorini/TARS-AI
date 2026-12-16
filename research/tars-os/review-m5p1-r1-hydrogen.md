# M5 P1 — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope `14e1d81..cf8e1eb`. **SIGN-OFF: REJECTED** — 7 P1, 6 P2, 2 P3 (all verified).

## P1
1. **m5_always_on_gate `classify_attempt` misses real ATTENDING**: reducer `_enter_attending` keeps
   `turn_id` unchanged (bumps only in `_enter_listening`/`_abort`); code requires `turn > base_turn`
   → ignores real ATTENDING snapshot, delays to LISTENING, misclassifies late wakes/AudioReady
   failure. Fix: accept `(state == ATTENDING and turn >= base_turn)` (+boot_generation) as well as
   `(turn > base_turn and state in ACCEPT_STATES)`; fix synthetic test fixtures to match reducer.
2. **`main()` incremental save / KeyboardInterrupt overwrite session with `attempts: []`**:
   closure `rows` in main never receives run_attempts' local rows; every on_row writes empty, and
   Ctrl-C/EOF interrupts before return → finally writes empty session. Fix: pass rows in or append
   `_row` in on_row; atomic temp+os.replace; catch EOFError too.
3. **Passive soak drops fast IDLE→LISTENING wakes and reports hours=0.0**: ATTENDING often <50 ms
   (fast pw-link check) so 50 ms poll skips it; observations only append on (state,turn_id) change so
   quiet soak → len==1 → hours 0.0 / per_hour None, or hours truncated to last event. Fix: count any
   transition IDLE→ACCEPT_STATES (+turn_id increments same boot_generation); always record
   start/end/heartbeat markers so hours is full monitored duration for live and analyze.
4. **Live precondition `state.json mtime <= 30 s` fails on healthy idle robots**: state.json written
   only on start/transitions/web; idle core never touches. Fix: check unit active + readable
   state.json/flags (or ActiveEnterTimestamp/bus health/boot_generation) rather than mtime; optional
   --skip-precondition/--max-state-age-s. (Same bug in m5_voice_memory_check `check_stack_active`.)
5. **m5_voice_memory_check.main() opens/mutates DB and double-JSONs on validation errors**: opens
   MemoryStore before out_dir/time/precondition checks; finally runs cleanup_tagged (ensure_owner_entity
   creates DB/Owner) and final print emits second JSON after early error JSON. Fix: validate before
   constructing store; cleanup only if drive_session entered or cleanup explicitly requested; return
   after early error exits.
6. **reminder_spoken_evidence 0.5 s race false-pass + unscoped full-log scan false-fail**: fired is set
   before async TTS; 0.5 s sleep can return True before rollback log arrives; scanning whole
   tars-core.jsonl matches earlier same-id failures/cancels/rollbacks across boots/runs. Fix: record
   log byte offset (or timestamp/boot_generation) before prompting, read only new lines, wait a
   realistic grace window and re-check status == fired at end (rollback → pending).
7. **m5_long_utterance_pipe.capture_raw blocking `stream.read()` without select defeats timeout**:
   blocks forever if pw-record stalls without EOF; stderr PIPE never drained/surfaced;
   `timeout_s or duration_s+10` treats 0.0 as unset. Fix: select+os.read bounded slices (or reader
   thread) keeping FakeProc seam; drain/include stderr; `timeout_s is not None`.

## P2
- **ambiguous attempts counted as false_rejects and toward --target; no IDLE wait/display between
  attempts**; confuser condition labelled false_reject. Fix: exclude ambiguous from false_rejects and
  --target completion; surface state/ambiguous; report generic accepted/rejected (+ confuser/negative
  flag).
- **`--passive-hours 0` silently runs attempt mode; NaN/`--poll-s<=0` unchecked:** use `is not None`,
  validate finite/>0 on all positive float flags incl --poll-s.
- **voice check: reminder wait ignores --reminder-delay-s** (use step_timeout+delay);
  **recall_q brittle to Whisper contractions** (accept what's/what is, code word/codeword);
  **_PROBE_WORDS common words + substring cleanup risks deleting real rows** (scope live cleanup to
  run-created rows or stricter tag/predicate/ID+time).
- **m5_second_speaker embeds raw untrimmed WAV with no VAD or <1200 ms check** (diverges from
  tars-audio trim_voiced_span + MIN_VERDICT_VOICED_MS) — trim/flag or explicitly require pre-trimmed
  ≥1.2 s clips and report short ones.
- **m5_long_utterance_pipe skips SileroVad in --wav mode and never resets stateful VAD** — load Silero
  in wav mode too (fallback energy), call vad.reset() if callable.
- **Corrupt WAV raises uncaught wave.Error/EOFError** in second_speaker and long_utterance_pipe —
  catch alongside (RuntimeError, OSError, ValueError).

## P3
- **second_speaker CLI/help inconsistencies:** --from-logs wording (tars-audio journald/audio.log,
  not core JSONL); --dry-run ignores from-logs and writes synthetic JSON into out-dir.
- **Tests bake wrong ATTENDING turn_id transition and miss critical paths:** no reducer-derived
  snapshots; no tests for Ctrl-C persistence, passive IDLE→LISTENING + quiet soak duration,
  --passive-hours 0, voice pre-open errors/slow rollback, stalled capture_raw timeout.
