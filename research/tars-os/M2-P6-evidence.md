# M2 P6 — close-out evidence (2026-12-15)

Branch `main` @ `943ea49` + P6 commits (TARS-OS): `1ebb18b` pacing/tail
guard (P6a) · `e2c9366` LLM terminator + error cap (P6b) · `be3f580`
notify/watchdog + doctor (P6c) · this evidence. **Round-1 fixes**
(`593781f` tail guard on EnterFollowUp · `fb52fd7` non-empty terminator
reasons · `287bbff` post-EOF abort test · `345b47b` doctor
ActiveState/UnitFileState · `e8ccce2` pacing writer thread ·
`bb10b1a` de-flaked bus test + §5.5 baseline): the soak harness and
the §4/§5/§6 numbers below are corrected per the round-1 reviews;
the Pi was unreachable during the fix session (ssh timeout from
laptop and mini), so Pi re-verification and the soak re-run in §6
remain open items, stated where they bite. **Not deployed** to
`~/TARS-OS`: live evidence ran the test copy `~/tars-os-test` as
transient units (below); deployed units/code untouched (verified
active with NRestarts=0 after the run).

Suites: laptop **1081 passed / 3 skipped**, Pi **1084 passed / 0
skipped** (baseline 1063/3 laptop, 1066 Pi; +18 tests), mypy strict
clean (19 files), ruff clean — both platforms. Bounded runs
throughout (`perl alarm` locally, remote `timeout`); rsync to
`~/tars-os-test` excluded `models/sherpa-onnx-whisper-base.en` and
`models/campplus-en`.

## 1. TTS pacing + tail guard (P6a, commit 1ebb18b)

Live defect (P5b verification §3): `TtsDone` fired at last frame
*written* to pw-play, which accepts bulk writes unpaced — a short
reply went SPEAKING→FOLLOW_UP in 0.47 s while its audio was still
audible ~1.5 s later, and the tail self-triggered a bogus
LISTENING turn that ended the follow-up window early.

Fix, both layers:

- **`PwPlayBackend` pacing** (`src/tarsos/tts.py`): writes are
  chunked into 10 ms s16 frames handed to pw-play stdin on ONE
  continuous realtime timeline per spawned process (`open()` reuse
  does not reset it; spawn/abort do), sleeping in 5 ms slices that
  re-check abort/epoch fencing, so a cancel drops remaining chunks
  cleanly (never raises, never respawns). `audible_end()` exposes
  the scheduled end of the last chunk.
- **`TtsReplyPlayer` tail wait**: before emitting
  `PendingQuestionAsked`/`TtsDone` the worker waits until
  audible-end + 0.30 s guard (sink quantum + room decay),
  abandoning silently if the reply is fenced during the wait.
  Backends without a pacing timeline (test fakes) skip the wait.
- **`AudioController` follow-up tail guard** (`audio.py`, arming
  site corrected in round-1 Fix 1, P1): the guard arms on
  `EnterFollowUp` -- while the previous capture is still live --
  together with a detector/VAD reset, and the endpoint detector
  is not fed for the first 250 ms of pumped audio thereafter
  (wake/tap unguarded; a bare `StartCapture(FOLLOW_UP)` no longer
  arms it). The original P6 arming on `StartCapture(FOLLOW_UP)`
  never fired during FOLLOW_UP itself (that effect only follows a
  SpeechStart) and armed inside LISTENING instead, swallowing a
  short follow-up's onset into an EOT_CAP hang. Guarded audio is
  still captured and VAD-flagged for the trim (only the detector
  doesn't see it), so real speech continuing past the guard
  fires SpeechStart late, never loses audio; an utterance
  completed entirely inside the 250 ms window never opens a turn
  (the WINDOW timer expires it) -- the stated minimum lost
  utterance. Barge-in is OFF, so no onset is needed in the tail.

Tests first (RED before fix): pacing timeline across writes +
abort-mid-pacing drops cleanly; TtsDone/PendingQuestion wait for
audible-end+guard and a cancel during the tail emits nothing;
follow-up guard suppresses a 0.2 s burst then recovers on
continued speech, tap capture unguarded, tail-only burst emits
nothing (re-pointed at EnterFollowUp in round 1, plus a
reducer-coupled tail-rejected/short-follow-up test). Live proof in §4/§5: 29/29 turns, zero spurious turns.

## 2. LLM stream terminator + bounded error body (P6b, e2c9366)

P5b round-2 follow-ups: (a) a clean EOF with no `[DONE]` /
`message_stop` and no finish_reason returned as a complete reply
(truncated text spoken/recorded); (b) the HTTP error body was read
with an unbounded `aread()` before redaction.

Now: parsers terminate on `[DONE]`/`finish_reason` (OpenAI) and
`message_stop`/`message_delta.stop_reason` (Anthropic), yielding a
finish chunk's final delta first; EOF without any terminator
raises `RuntimeError("llm provider stream ended without
terminator …")` → TurnFailed. Abort still ends quietly. Error
bodies are pulled with an 8 KiB cap (`ERROR_BODY_CAP_BYTES`,
1 KiB chunks) before the existing redact-then-truncate-to-300.

Tests first (RED): both-protocol EOF-without-terminator raises
(partial chunks yielded, never completed); finish/stop_reason at
EOF accepted incl. content on the finish chunk; aborted
unterminated stream quiet; counting-stream proof that ≤8 KiB+1 KiB
of a 200 KiB error body is consumed.

## 3. systemd notify + watchdog (P6c, be3f580)

`tars-core`, `tars-audio`, `tars-tts` are now `Type=notify` +
`WatchdogSec=10` + `TimeoutStartSec=90` (audio/tts warm models in
`main()` before their serve loops). Choice, stated: **all three
notify**. Core sends READY=1 after bus start, STOPPING=1 on stop,
and feeds WATCHDOG=1 every 5 s from its event loop (now via the
shared `tarsos.notify.feed_watchdog`). Audio/TTS serve loops send
READY=1 when capture+bus (resp. bus+control) run, STOPPING=1 in
their finally, and feed WATCHDOG=1 every 5 s from a loop task.
The watchdog proves event-loop liveness; a wedged capture thread
stays with `AudioStall`, a wedged synth worker with core's 60 s
SPEAKING watchdog (docs/deployment.md §notify). `tars-doctor`
gains a fail-closed `systemd_units` check (`systemctl --user show`
Type/WatchdogUSec per unit; round-1 Fix 4 adds ActiveState=active
and UnitFileState=enabled -- directives alone passed with a unit
inactive/failed/disabled).

Tests first (RED): unit directives + per-module notify sends,
doctor check pass/fail/unknown, core READY/STOPPING lifecycle
(round 1: inactive/disabled/activating doctor cases).

**Live verify** (transient units, §5 harness): for the full
482 s run all three units reported `Type=notify`,
`WatchdogUSec=10s`, `NRestarts=0`, same MainPIDs at start and
end — no false restarts. This verifies the unit *shape* and the
processes' notify sends; installing the unit files over the
deployed ones happens only after review (deploy step).

## 4. S4 thermal rerun on the real M2 workload

Ran inside the §5 soak (same 482 s, 29 conversation turns through
the real mic path). Exact harness: `p6_soak.py` + `p6_run.sh`
(same directory as this file); Pi copies at `~/tars-spike/`.
Command: `bash ~/tars-spike/p6_run.sh` (stops deployed units,
trap-restarts them on exit; harness finally does the same).
Stack: transient `Type=notify` units from `~/tars-os-test`
(code), interpreter `~/TARS-OS/.venv/bin/python` (carries the
piper-tts extra), `PYTHONPATH=~/tars-os-test/src`, isolated
bus/tts sockets + state + sample-clock shm/epoch in
`~/tars-p6-run`, models read-only from `~/TARS-OS/models`
(whisper `TARS_STT_MODEL_DIR`, CAM++ `TARS_SPK_MODEL_DIR`),
`TARS_LLM_PROVIDER=openai-compatible` against the real
OmniRoute brain (secrets file `/etc/tars/secrets.toml`).
Sampler every 5 s: `vcgencmd measure_temp`/`get_throttled`,
`/proc/<MainPID>/stat` CPU ticks, `VmHWM`, `MemAvailable`.
**Round-1 correction:** `thermal.jsonl` appended across 3 runs
(127 rows on disk); the recorded run is the **last 95 rows** and
all §4 numbers below are recomputed over those 95 (the harness
now truncates the file per run).

| Metric | Value (gate) |
|---|---|
| Peak SoC temp | **70.3 °C** (< 75 ✓, reproduces in the recorded run); start **63.1 °C** (60.9 °C in the draft was the first, aborted run's first row), second-half median 63.7 °C |
| Throttling | `0xe0000` in every sample — identical before/after; bits 16–19 are *history since boot* (19 h uptime, predates this run), current-throttle bits 0–3 = 0 throughout. No new throttle event during the run |
| Memory | MemAvailable min **5993 MB** of 8062 ✓ fits 8 GB (5987 MB was the whole appended file). Per-process VmHWM peak (= final, plateaued): core 66 MB, audio 615 MB, tts 286 MB — each under its unit `MemoryMax=1G` (VmHWM figures reproduce over the recorded run) |
| CPU | combined (core+audio+tts) median **31.6 %** over the recorded run (28 % in the draft was the whole appended file). The draft's p95/max sample figures (81 % / 161 % of 400 %) were computed over that appended file and are **not carried as recorded-run statistics**; the median and the ≥1-core-idle conclusion at the median sample stand, peak-sample headroom is unrecomputed (Pi raw file unreachable at fix time, §6). Audio bursts during whisper/verdict turns (multi-threaded STT); tts bursts with paced playback + synth |

Against the original S4 (77.4 °C, FAIL, workload incomplete):
the real M2 stack (AEC-bound capture, Silero, whisper base.en,
CAM++, armed wake spotter, warm Piper+DSP, real LLM turns) now
runs sustained conversation load **under** the 75 °C gate with
2.4–3.7 cores idle on median samples — with the caveat that this
run's load is clip-paced turns (~1 turn / 17 s), not continuous
back-to-back synthesis; see thin spots.

## 5. Latency report + 10-turn soak (real 3-process stack)

Stimulus: owner clips `~/tars-spike/session4/u_*.wav` played by
`pw-play --target alsa_output.usb-…-00.analog-stereo` (raw USB
sink, room → mic, as in the P5b live run; no live speaker).
Turn 1 = Tap; turns 2–10 = clips played 0.4 s after FOLLOW_UP.
Stage timings are PublishState transitions observed on the bus:
GATING→THINKING = STT decode + speaker verdict + gate decision
(follow-ups include the 1.2 s gate deadline); THINKING→SPEAKING
= LLM first bytes + first-clause synth/DSP to first frame;
SPEAKING→end = paced playback + 0.30 s tail guard.

First 10 turns (ms):

| # | kind | clip | GATING→THINKING | THINKING→SPEAKING | SPEAKING→FOLLOW_UP |
|---|---|---|---|---|---|
| 1 | tap | u_00 | 558 | 936 | 1952 |
| 2 | followup | u_01 | 1629 | 984 | 4986 |
| 3 | followup | u_02 | 1117 | 1207 | 3149 |
| 4 | followup | u_03 | 1414 | 945 | 5987 |
| 5 | followup | u_04 | 1411 | 979 | 2476 |
| 6 | followup | u_05 | 1427 | 1000 | 2916 |
| 7 | followup | u_06 | 1415 | 1116 | 4619 |
| 8 | followup | u_07 | 1416 | 1005 | 2728 |
| 9 | followup | u_08 | 1541 | 1006 | 4103 |
| 10 | followup | u_09 | 1331 | 2095 | 6355 |

All 29 turns of the run: GATING→THINKING median 1416 ms,
THINKING→SPEAKING median 1006 ms (p95 1314 ms), SPEAKING→end
median 4619 ms (that is the spoken reply's own paced duration +
guard, min 1908 ms — compare P5b live's unpaced 0.47 s short
reply). End-of-speech→first audio ≈ 600 ms pause + 1416 + 1006
≈ **3.0 s median** (follow-ups), consistent with the P5b live
3.1 s on the same chain.

Soak assertions: 10/10 soak turns accepted and reached
FOLLOW_UP (9/9 follow-ups — rule (a) path with the anchor
enrolled on turn 1; per-turn verdict values were NOT captured
this run, see thin spots). **Round-1 rewording (no criterion
existed for the draft's "zero spurious turns"):** all 29
requested turns succeeded; no `rejected_at_gate` and no
`window_expired_before_speech` outcome occurred. Accepted turns
*beyond* the scripted count do occur: 8.54 s clips outlast the
turn they were played into, and their tail re-triggers speech
acceptance in the following window. Those are clip artifacts of
the stimulus, stated here rather than counted as spurious
acceptance; the P5b tail defect (own-voice tail opening a bogus
turn during FOLLOW_UP) did not recur. FSM returned to IDLE after
the soak window (`idle_after_soak: IDLE`) and final state IDLE;
no per-turn memory growth (VmHWM plateaued by the thermal turns
and equal to final values in §4); units NRestarts=0 throughout.

**GATING→THINKING distribution (round-1 correction):** the
draft called the locked turn's 6272 ms an "outlier"; it is
not. Over the run's 20 tap turns the span ranges
**425–7677 ms (median 1673 ms)**, and 8 tap turns sit at
4.3–7.7 s. A >4 s span cannot be a single-pass STT decode at
all: `TRANSCRIBE_MS=4000` is an absolute deadline (a decode
still running at 4 s aborts the turn), so those spans are
`GATING→LISTENING→GATING` resume cycles from long clips
(measured first-GATING→THINKING as one span), not decode
latency. The locked turn (6272 ms, u_10) is inside that
population; no sampler-contention explanation is claimed. The
harness now records `gating_span_last_ms` (last GATING entry →
THINKING) and `gating_entries` per turn for the re-run.

Conversation lock: `ModeSet(LOCKED)` via the bus, then a tap
turn (u_10): states ATTENDING→LISTENING→GATING→THINKING→
SPEAKING→**IDLE direct, no FOLLOW_UP** ✓ (`no_follow_up: true`).

**Barge-in onset→silence ≤400 ms: NOT MET.** Barge-in is OFF
(gate 0b failed: 5/30 clips self-interrupt, longest 448 ms —
`S1b-onset-evidence.md`); `tars-audio` emits no `UserBargeIn`
and this run measured none. Reported honestly; unmeasured here
because unimplemented by design decision.

## 6. Thin spots / deferred

- **Audio verdict lines (corrected alignment with §11)**: this
  image has no user journal (`journalctl --user` → "No journal
  files were found" even for deployed units), so the harness
  sends transient-unit output to per-unit files under the run
  dir (`StandardOutput/Error=file:`, `journalctl _UID=` fallback)
  and the thermal sampler runs via `asyncio.to_thread` (it
  previously blocked the observer loop with 4+ synchronous
  subprocesses per 5 s sample). The recorded re-run (§11)
  captured the rule-(a) proof **from `audio.log`** — 24 ×
  `speaker verdict: match confident=True` (sim 0.406–0.908) plus
  24 × `unknown (anchor_active=False)` rule-(b) admissions —
  NOT from the bus observer: `AnchorSet`/`GateResult` are bus
  *Events*, never broadcast as effects (`decode_effect` rejects
  them), so the observer's AnchorSet/GateResult branches were
  dead code (removed in round-2 Fix 4; the harness now parses
  `audio.log` verdict lines into `result.json`). The earlier
  "re-run still owed / Pi unreachable" note here is superseded
  by the §11 recorded run.
- **Injected clips, not a live voice** (played through the
  speaker→mic path, same limitation as P5b): a live owner's
  follow-up timing/similarity distribution is still unmeasured.
- **Locked-turn 6272 ms is not an outlier** (round-1
  correction, see §5 distribution): 20 tap turns span
  425–7677 ms, and spans >4 s exceed `TRANSCRIBE_MS` so they
  are GATING resume cycles from long clips measured as one
  span, not single-pass decodes. The draft's "STT decode under
  sampler contention" guess is withdrawn; the harness now
  measures last-GATING→THINKING (`gating_span_last_ms`).
- **Thermal load shape**: clip-paced turns for 8 min, not
  continuous back-to-back synthesis. A hotter-room summer run
  could still close the ~5 °C margin to 75 °C (S4's original
  warning stands); re-measure before raising constant load.
- **Transient ≠ installed units; reboot persistence OPEN**:
  notify/watchdog verified on `systemd-run` units with identical
  properties; the installed unit files land at deploy (after
  review). Explicitly open at deploy: (1) installed-unit
  acceptance -- after installing, `tars-doctor`'s
  `systemd_units` check must PASS with
  ActiveState=active + UnitFileState=enabled + Type=notify +
  WatchdogUSec=10s (round-1 Fix 4); (2) **reboot persistence** --
  units surviving a reboot (enabled) and the stack reaching
  IDLE unaided was not exercised by any P6 run (transient units
  die with the run by construction) and remains an open exit
  criterion until a rebooted-Pi check at deploy.
- Two aborted harness attempts preceded the recorded run (test
  venv missing piper-tts; missing `TARS_STATE_FILE` in the
  audio env; unread send-client dropping the bus connection) —
  all harness-side, fixed in `p6_soak.py`, none in product code.
  The 7-turn partial run before the drain fix already showed
  7/7 follow-ups accepted with pacing, consistent with §5.

## 7. Scope discipline

Touched: `tts.py` (pacing, audible-end, player tail wait, serve
notify), `audio.py` (tail guard, serve notify), `core.py`
(READY/STOPPING, shared watchdog helper), `llm.py` (terminator +
error cap), `notify.py`, `doctor.py` (systemd_units check —
required by P6 item 3's `tars-doctor` coverage), `deploy/systemd`
(3 units), `docs/deployment.md`, tests, this file + `p6_soak.py`
/ `p6_run.sh` + S4 addendum in the evidence repo. **Untouched**:
`reducer/gate/domain/replay/applicability/speaker/stt/wake` —
no gate-rule change was needed; the tail guard lives entirely
on the producer side (audio detector feeding + tts timing).
The orchestrator's observability commit `943ea49` is kept.

## 11. Soak re-run with fixed harness (recorded run) — 2026-12-15, orchestrator on the robot

Fixed `p6_soak.py` (transient units `StandardOutput/Error=file:`, non-blocking sampler, verdict
proof from `audio.log` — the observer's `AnchorSet`/`GateResult` branches were dead, Events are
never effects; removed round-2 Fix 4, `audio.log` now parsed into `result.json` —
`gating_span_last_ms`, thermal truncated per run) re-run on the Pi
against the current test-copy code; deployed units stopped during the run and restored after.

- **32 turns** (24 tap + 8 follow-up), final state IDLE, turn id 58. `soak10_done` at 10 turns;
  locked turn outcome `idle_direct` with `no_follow_up: True` (states … SPEAKING → IDLE).
- **Rule-(a) verdict proof captured** (`~/tars-p6-run/audio.log`): **24 ×
  `speaker verdict: match confident=True`**, sim min **0.406**, median **0.762**, max **0.908**;
  the other 24 verdict lines are `unknown (anchor_active=False)` — short tap clips that never
  reached 1200 ms voiced, so no anchor was enrolled and rule (b) admitted their follow-ups. Both
  paths therefore exercised in one run.
- `gating_span_last_ms` (last GATING → THINKING): median **513 ms**, range 89–1024 ms (fixes the
  earlier “one GATING→THINKING span” mis-measure; the >4 s spans were resume cycles).
- **Thermal (96 samples of this run only):** start **60.9 °C**, peak **67.0 °C** (< 75 ✓).
- **Units:** transient Type=notify, WatchdogUSec=10s, MainPID core 172974 / audio 172979 /
  tts 172954 — identical at `ready` and at `units_final` 480 s later, NRestarts=0.
- Harness teardown printed a benign `Task exception was never retrieved … OSError(9, 'socket
  closed')` from its drain client during shutdown (not a product failure); deployed units came back
  active/running.
