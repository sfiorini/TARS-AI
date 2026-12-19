# M6 Motion P4 — `tars-servo` process + core/TTS integration + emotion bias (closure evidence)

Status: **CLOSED** — implemented, formally reviewed 2/2 after R1–R4, deployed and enabled on the
robot `2026-12-18` (owner hardware go given; robot secured/legs free).
Deployed commit: `12d45b3` (M6 P4 fixes) on top of `7c29714` impl + `165bec8` docs + R1 fixes
`7b45a4b`/`29a0138` + R2 fixes `1b2c72a` + R3 fixes `12d45b3`; `main` pushed to `sfiorini/TARS-OS`.
Robot `tars` (`192.168.254.156`): units `tars-core`, `tars-audio`, `tars-tts`, **`tars-servo`**
all active (tars-servo enabled, NRestarts=0), state IDLE normal, boot_generation
`55-9a59faaf28644b618248f0aa9e563572`, epoch 31, **doctor 10/10 PASS** (PCA9685 verified from
active servo owner health: MODE1 0x20, MODE2 0x04, PRESCALE 121; servo_unit active/enabled).

## Package
- New: `src/tarsos/servo_main.py` (`python -m tarsos.servo_main`), `motion_config.py`,
  `motion_cues.py`, `sample_clock.py` (clock reader extracted from audio, audio re-exports),
  `servo_health.py`, `servo_lock.py`, `deploy/systemd/tars-servo.service`.
- Core/TTS: `ClauseGestureAdapter` wired into `CoreLoop.clause_gesture` (greeting→greet,
  farewell→wave, question→tilt, thanks→nod, uncertainty→shrug, else CoSpeechEngine round-robin);
  deterministic MVP emotion = positive-affect keyword lexicon over assistant clause text →
  `happy` (only shipped emotion), L1 bias expires to neutral via servo-side TTL (default 30 s);
  dials env `TARS_MOTION_ENABLED`, `TARS_MOTION_TIME_SCALE` [0.8,1.25],
  `TARS_MOTION_AMPLITUDE` [0.7,1.2], `TARS_MOTION_EMOTION_TTL_S` [1,600]; strict parse/refusal.
- Servo process owns PCA9685 via existing P2 `ServoLoop`/driver + P3 `LayerMixer`; clock
  sample_dt from packed shared-memory sample clock; consumes PlayGesture/PlayAck/CancelTTS/
  FlushStream/PublishState effects; single-writer runtime (bus receiver queues → loop thread
  applies); 50 Hz loop with safety core; Type=notify + WatchdogSec=10; READY after init + first
  frame; watchdog fed only on frame progress; clean-stop arms FULL_OFF first, legs hold, SLEEP.
- Safety/supervision hardening (R1–R3 fixes): active-only throttle bits (`get_throttled & 0xF`;
  robot steady state 0xe0000 historical logged only on transition); faulted loop exits promptly,
  safety faults exit 4 (RestartPreventExitStatus=4 5, parked until owner clears), ownership
  conflict exit 5, chip absent exit 3 restartable under explicit StartLimitIntervalSec=60 /
  StartLimitBurst=5; stop propagation direct from signal callback + first statement of
  serve_servo finally; stop checks before init and at every power stage boundary; asynchronous
  stage throttle probes within the 75 ms gap (pending/timed-out/unexpected-exception → fail-safe
  abort); I2C_RDWR combined reads require exactly 2 completed messages; PCA9685 process-lifetime
  flock `~/.run/tars/servo.lock` with 3 s/50 ms startup retry; owner-published atomic health
  `$XDG_RUNTIME_DIR/tars/servo-health.json` (schema 1; doctor verifies fresh ≤3 s active health
  tied to lock pid/session/boot + MODE1/MODE2/PRESCALE, lock-free path uses combined I2C reads;
  recheck accepts newer matching fresh snapshot); bounded histories (deque 256 / driver events);
  join-timeout = shutdown failure; optional INA260 transient OSError unwired after 3, ServoFault
  still fatal; gesture trigger records final dispatched clip.
- Doctor: 10 checks (new `servo_unit`; `pca9685` owner-health aware). Limitations: L22 updated
  (SIGKILL / blocked I2C cannot confirm de-energise — D1 frozen hardware), L38 (clause-send stamp
  leads audible onset by unmeasured synth latency; idle life = L3 breath).

## Review rounds
- R1 (qwen4-max + gpt-6.3-astra medium): both REJECTED — 5 P1 (fault re-energise loop, startup
  stop energise, bus never reconnects, unenforced ownership/doctor race, historical throttle bits
  parking loop), 3 P2 (start limit, unbounded histories, READY/watchdog on zero-frame loop,
  join-timeout success), P3s (INA260 OSError, trigger log).
- R1 fixes: `7b45a4b` + owner-health `29a0138` (doctor would otherwise always fail pca9685 while
  servo owns lock — orchestrator continuation). R2 both REJECTED: astra P1 stop propagation race,
  P2 sync throttle probe breaks 50–100 ms stage spacing, P2 I2C completed-count ignored; qwen4
  P2 doctor exclusive probe race parks tars-servo via exit 5, P3 throttle log spam, P3 doctor
  snapshot byte-identity recheck.
- R2 fixes `1b2c72a`. R3: qwen4 APPROVED (1 P3 slow-probe >75 ms fails safe/parked, documented);
  astra REJECTED: P1 serve_servo finally stop ordering race, P2 unexpected async probe exception
  swallowed. R3 fixes `12d45b3`: R4 both APPROVED. Ledgers: `review-m6p4-r{1,2,3,4}-*`.

## Verification
- Laptop full: **2,984 passed / 7 skipped**; Pi scratch full: **2,987 passed / 4 skipped**;
  focused servo: 111 passed; strict mypy **41 files**; ruff clean both platforms.
- Mutations: 16/16 (R1 fixes) + 6/6 (R2) + 2/2 (R3) implementer + independent orchestrator /
  reviewer kills (throttle mask, fault signal, stop checks, bus reconnect, ownership lock,
  combined-read count, bounded histories, READY gating, join timeout, INA260 unwire, trigger log,
  stop-finally ordering, unexpected-probe latch).
- Deploy verify (robot, after owner go): rsync code-only with §5 excludes; unit installed,
  `enable --now tars-servo`; journal `tars-servo serving ...`; health file shows
  `status active`, `mode1 32 (0x20), mode2 4, prescale 121`, age <1 s; bootstrap:
  `motion: clause-gesture seam wired (M6 P4 adapter)`; `systemd-run --user ... doctor` 10/10 PASS.
  No live motion clips commanded in this deploy step (servos energised to reference pose by the
  power sequence; hardware gesture/no-brownout/clean-stop verification is M6 P6 with owner go).

## Residuals
- L22 (D1): SIGKILL or blocked I2C can prevent confirmed de-energisation; join-timeout reports
  failure but cannot prove park.
- Slow stage throttle probe >75 ms gap aborts startup safely (exit 4, parked) under transient
  load; typical vcgencmd latency 10–40 ms; measure under load in M6 P6 hardware session.
- Clause send-time stamp leads audible onset by unmeasured synthesis latency (L38).
- `CoSpeechEngine` maybe_idle/on_turn_end unwired in P4 MVP (idle life = L3 breath).
- Servo RSS under MemoryMax=1G unmeasured until M6 P6/M10 soak.
- Next: M6 P5 Studio v2, M6 P6 supervised hardware verification (owner go), then M8 Skills.
