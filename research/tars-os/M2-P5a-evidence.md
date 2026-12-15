# M2 P5a evidence — TTS bus channel + turn loop with stub brain

Branch `main` @ `a9f9000` (P1–P4 approved) → five commits, tests
first per part, bounded runs throughout (`--timeout=60`, remote
commands wrapped in `timeout`). Deployed `~/TARS-OS` on the robot
was **not** touched (verified after the run: no `llm.py` there,
services still active on the old code); all robot work ran from
`~/tars-os-test` (single-source rsync, whisper model dir and ack
wavs excluded) with isolated sockets under `~/tars-p5a-run/`.

Suites: laptop **927 passed / 2 skipped** (929 collected;
baseline 888/2); Pi **929 passed / 0 skipped**; mypy strict clean
(18 files, was 16); ruff clean.

## What shipped (TARS-OS commits)

- `2ff9bd7` Part 1 — `tarsos.llm`: `LlmProvider`/`LlmStream`
  (async-iterable text deltas + sync `abort()`, shaped for P5b
  streaming chat), name registry (`stub` only in P5a), unknown
  provider/language refused at config load (mirrors STT/TTS).
  Stub echoes the last user message in two chunks
  (`You said: <transcript>.`). Red: `ModuleNotFoundError`; green: 10.
- `43225d7` Part 2 — `tarsos.tts_channel`: dedicated core→tts
  control socket (`$TARS_TTS_SOCK`, default `~/.run/tars/tts.sock`,
  SEQPACKET, 0600, tts-owned; stream-framed fallback only where
  SEQPACKET is absent). Framed JSON `synthesize`/`end`/`cancel`
  `{turn_id, generation, boot_generation, text?}`. **No domain
  change** (the plan §1.3 sketch proposed a bus command family;
  the socket was chosen instead — contract in
  `docs/tts-channel.md`). Red: `ModuleNotFoundError`; green: 9
  (round-trip, reconnect, malformed-drop, 0600, oversize).
- `3582ff7` Part 3 — `TtsReplyPlayer` + `serve_tts` + bus-default
  `main()` in `tts.py`. Player: one worker thread plays control
  clauses FIFO via `TtsController.say` (new `on_first_frame`
  callback); emits `TtsFirstFrame`/`TtsDone`/
  `TurnFailed{reason}` with exact `(turn_id, boot_generation)`;
  `PlayAck` → cached clip zero-synthesis; `CancelTTS`/
  `FlushStream` → prompt backend abort; generation fence drops
  late clauses without synthesis. Red: `ImportError`; green incl.
  a full CoreLoop bus round-trip hardware-free. Bare
  `python -m tarsos.tts` is now the production bus path;
  `--stdin` keeps the P3 harness (existing test updated).
- `a2332bd` Part 4 — turn engine in `core.py`: on `StartThinking`,
  mint the reply `generation` (monotonic), snapshot the transcript
  from the THINKING World, stream the provider, buffer deltas into
  clauses, send via `asyncio.to_thread`; `end` at stream end.
  Cancel effects fence the generation synchronously + abort
  stream/task + control-cancel. Provider/channel/empty failures →
  `TurnFailed` (exact ids) through the trusted internal path.
  Unwired core keeps the M1 `THINK_TIMEOUT` path byte-for-byte.
  `main()` wires stub provider (unknown refused, exit 1) + control
  client. Red: `ImportError: _extract_clauses`; green: 10
  (stub loop, follow-up without wake, locked→IDLE, cancel fence,
  provider/empty/channel failures).
- `4c59090` Part 5 — `docs/tts-channel.md` contract,
  `docs/deployment.md` turn-engine/TTS sections, unit env
  (`TARS_TTS_SOCK` both, `TARS_LLM_PROVIDER=stub` core), M2 plan
  §1.3 RESULT note.

**Boot fencing choice (stated):** `boot_generation` travels **in
the control commands**, stamped per reply by core, and tts stamps
it verbatim onto its bus events. (State-file reads, as tars-audio
does, were rejected: the command is exact per reply and cannot
race a core restart.)

**Generation:** one per assistant reply, core-minted monotonic;
fenced at both ends (core never sends for a cancelled generation;
tts drops queued/late clauses for fenced generations and for
wrong `(turn, generation, boot)` tuples).

`PendingQuestionAsked` emission is **not** in P5a (stub asks no
questions) — P5b with the real LLM, as briefed.

## Robot E2E (2026-12-15, Pi 5, real processes)

Harness `~/tars-spike/p5a_e2e.py` on the robot (data
`~/tars-p5a-run/result.json` + `effects.jsonl`): real
`tars-core` (test copy, stub, real bus + real epoch shm from the
deployed tars-audio) + real `tars-tts` (test code, deployed-venv
Piper, `tars` voice speaker 5, persistent `pw-play` →
`echo_cancel_sink`), fake-audio bus driver injecting Tap/
AudioReady/VadSilence/TranscriptReady at exact ids (the brief's
"injected clip" allowance; the mic path itself is P1–P4's), sink
monitored with `pw-record --target echo_cancel_sink`. SEQPACKET
was live on both sockets (`transport: seqpacket` in core log).

State sequence (observer `PublishState` effects, harness clock):

| step | transitions (t, s rel. harness start) |
|---|---|
| Tap turn | ATTENDING 1.411 → LISTENING 1.432 → GATING 1.442 → THINKING 1.445 → SPEAKING 1.885 (**440 ms** THINKING→first frame, incl. synth) → FOLLOW_UP 1.888 |
| Follow-up (no wake) | SpeechStart → LISTENING turn 2 (1.898) → GATING 1.910 → THINKING 3.112 (1.2 s gate deadline: fake driver sent no GateResult; real audio does — unit tests cover that path) → SPEAKING 3.417 → FOLLOW_UP 3.420 |
| Window expiry | IDLE 7.422 (4.0 s after FOLLOW_UP ✓ real timer) |
| Locked mode | ATTENDING→LISTENING→GATING→THINKING→SPEAKING 8.089→**IDLE 8.092 direct** (no FOLLOW_UP in the segment ✓) |
| Cancel | SPEAKING 9.340, Tap sent → ATTENDING published **13 ms** later (CancelLLM/CancelTools/CancelTTS/FlushStream effects observed) → IDLE 10.850 (ATTENDING timeout) |

Ack: `PlayAck` effects observed 20–21 ms after each Tap send
(bus-side); the cached clip played on every Tap (sink spans at
each tap). The ≤80 ms sink-onset figure is **not re-demonstrated
in this run** (see caveat below); it rests on the P3b measurement
for this same voice/speaker/clip path (clip head 22 ms) plus the
20 ms bus latency measured here.

### Caveats — measured, not hidden

- **Sink delivery is still the P3 flaky environment.** Sink
  monitor spans are attenuated/bursty (peak ≈975/16384 ≈ ×0.06 on
  the t2 reply, 30 ms blips elsewhere — the exact P3 §4
  signature), and in this run pw-play's stdin accepted whole
  clauses without realtime pacing, so `SPEAKING` measured
  **3 ms** process-side (first frame written → final frame
  written) while the audible tail on the monitor stretched
  ~0.2–1 s at ×0.02–0.06 level with ±1 s pipeline-delay
  uncertainty. Consequences, stated plainly: (1) process-side
  state/timing above is exact; (2) `TtsDone` (hence FOLLOW_UP)
  gates on last-frame-*written*, which in a healthy sink trails
  audible playback by the backend buffer only — in this sink
  state it does not track audible duration at all; (3) the
  cancel step therefore demonstrates the **process-side** stop
  (13 ms Tap→ATTENDING; backend abort unit-measured on the Pi
  in the player tests) and **not** a sink-side tail — sink-side
  remains the P6 persistent-stream caveat from P3, unchanged.
- The follow-up turn above waited out the 1.2 s gate deadline
  because the fake driver sends no `GateResult`; with real
  tars-audio the verdict arrives promptly (P4). Unit/integration
  tests exercise the GateResult path.
- Thin spots in tests: the player supersede branch (newer
  generation replacing a live reply) is implemented but only
  indirectly covered; `_extract_clauses`' word-cap branch is
  untested (sentence paths are).
- `main()` now also honours `TARS_BUS_REQUIRE_SEQPACKET=0` for
  the core bus (previously hard-required); production default
  remains seqpacket-required.
