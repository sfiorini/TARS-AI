# D18 — entry points (always-on wake + configurable tap): evidence (2026-12-15)

Scope delivered in TARS-OS `main` (base `ba95a08`; `memory.py` untouched):

- `1ec625e` — P1 config + reducer C4 relaxation + core wiring
- `fe72207` — audio always-on spotting with 1 s cooldown
- `bbed3d5` — web `POST /api/tap`, `POST /api/entry`, state flags
- docs commit (deployment env rows, STATE.md) on top of those

**NOT deployed** to `~/TARS-OS` on the robot (awaiting review sign-off).
All Pi runs used the `~/tars-os-test` scratch with the model-dir rsync
excludes; the deployed `tars-core`/`tars-audio`/`tars-tts` stayed up
throughout (verified `active` after measurements).

## Design choices (stated for review)

1. **Shared parser** `src/tarsos/entrypoints.py` (`EntryPointConfig`,
   `parse_strict_bool`, `entry_point_config_from_env`) used by both
   `tars-core` and `tars-audio`. Strict values only:
   `1/0, true/false, yes/no, on/off` (case-insensitive, trimmed);
   anything else refuses naming the variable. Defaults both on.
   Both-off raises `EntryPointConfigError(ValueError)` ("both off…").
2. ** `EntryPointsSet` boot fencing**: carries `boot_generation=""` and
   is dropped on mismatch, following the B2 turn-scoped pattern.
   (`ModeSet`, the older config event, is unfenced — it predates that
   style; the choice was to fence the new event.) Core stamps its
   current boot generation in `apply_entry_points`.
3. **Reducer**: unarmed `WakeDetected(arm_id=None)` accepted iff
   `world.always_on_wake`; numbered arms keep the exact C4
   armed-window rule (existing C4 tests pass unmodified — none of them
   used unarmed wakes, so no test needed `always_on_wake=False` added).
   `Tap` dropped when `tap_enabled` is false. `EntryPointsSet` updates
   both flags in any state, is **ignored entirely** (returns the input
   world, no effects) if it would set both false, and when tap is
   disabled clears `armed_until_ms` + emits `CancelTimer(ARM_EXPIRY,
   arm_id=<current>)` (best-effort by (turn, arm) identity; the fence
   via `armed_until_ms=None` makes any late numbered wake/timer a
   no-op regardless). `applicability.py` unchanged: entry events are
   not evidence events, the predicate returns APPLICABLE for them.
   Replay: v2 key set auto-includes the new World fields; the v1
   migration now also supplies both flags `True` (pre-D18 behaviour).
4. **Core**: constructor kwargs `always_on_wake/tap_enabled` (both-off
   `ValueError`), seeded into the initial World and preserved across
   the boot-world replacement in `start()`. `apply_entry_points()`
   (raises on both-off before dispatch) and `inject_tap() -> bool`
   mirror `apply_mode`'s any-thread dispatch; both go through the
   reducer. `main()` parses env after logging is configured and
   before the secrets read — both-off/non-strict = exit 1 with the
   refusal in the JSONL log (tested). State file publishes both flags.
5. **Audio**: `AudioController(always_on_wake=...)` (default False =
   pre-D18 armed-only, preserving existing controllers/tests).
   Always-on feeds every block; armed hits still take the numbered
   path first. On an always-on hit: emit `WakeDetected(arm_id=None)`
   (turn = last-known PlayAck/StartCapture turn, as before), reset
   the detector, 1 s cooldown during which the detector is **not fed
   at all**. Detector exceptions in always-on mode reset + cooldown
   (cannot "disarm" the mode). `main()` validates the shared config
   in the same pre-clock block as STT: both-off/non-strict = exit 2,
   no epoch bump, no shm segment (tested both values).
   **Runtime-toggle limitation (stated plainly):** the reducer flag
   is the acceptance authority, so a web toggle **off** takes effect
   immediately (unarmed hits dropped, tap dropped). A web toggle
   **on** while the audio process runs with `TARS_WAKE_ALWAYS_ON=0`
   produces no unarmed hits until tars-audio is restarted with
   `=1` — documented in deployment.md/unit comments.
6. **Web**: existing bearer+Origin auth on both mutations; loopback
   unchanged. `POST /api/tap` → **409** when tap disabled (choice:
   authenticated but state-conflicting; 403 stays for authz).
   `POST /api/entry` → strict-bool body (`StrictBool`, extra fields
   forbidden: `"yes"`/`1`/missing/extra all 422), both-false → 422
   *before* dispatch, valid change returns the flags in force.
   `create_app` entry bindings follow the mode anti-split-brain rule
   (writable requires entry pair + tap_sink bound to the core;
   read-only requires `entry_source_from_state_file`, forbids sinks).
   Existing mode-only test constructions were updated to wire entry
   fakes — mechanical, no assertion weakened.

## Tests (red first, per part)

| Part | Red shown | Green |
|---|---|---|
| config/reducer/core | `ImportError: EntryPointsSet` at collection | 43 tests in `tests/test_entrypoints.py` + relay: `test_v1_world_key_set` updated for 2 new World keys (44-key v1 set unchanged) |
| audio | `TypeError: unexpected keyword 'always_on_wake'`; both-off `main()` ran into serving pre-fix (killed by pytest timeout) | always-on feed/cooldown/armed-precedence/off + main exit-2-no-epoch-bump-no-shm (both-off and non-strict) |
| web | `TypeError: create_app(...)` unexpected kwargs (fixture errors) | tap 200/409/auth, entry toggle/422-both/strict-body/auth, state fields, half-wired refusals, read-only 503s, core-bound integrated tap+entry |

Full suites at `bbed3d5` (+docs):

- Laptop: **1216 passed / 3 skipped** (baseline 1153/3 → +63)
- Pi scratch (SEQPACKET): **1219 passed** (baseline 1156 → +63)
- `mypy` strict clean (21 files, was 20 — new `entrypoints.py`), `ruff check .` clean — both platforms

## Hardware measurement: continuous spotting CPU/RSS/thermal (Pi 5)

Method: scratch `python -m tarsos.audio` (`main()`, production
capture+bus loop) on the Pi, real `pw-record` backend bound to
`echo_cancel_source` (live AEC chain), real `OwnerSpotter`
(`models/wake-tars.npz`, sha256-verified load in log). Isolated from
the deployed stack: own bus sock / shm name / epoch file / state file
under `~/tars-os-test/run/`; STT and speaker embedder disabled via
their fail-soft missing-model paths (`TARS_STT_MODEL_DIR`/
`TARS_SPK_MODEL_DIR` → nonexistent) so capture+spotting is measured
without idle model threads. 20 s warmup excluded, then 120 s steady
per mode; CPU from `/proc/<pid>/stat` utime+stime deltas, RSS from
`/proc/<pid>/status`, temperature `thermal_zone0` every 15 s.
Deployed old-code stack ran throughout (same background both runs).

| Mode | % of one core | CPU-s / 120 s | RSS start→end | Temp start→end (samples) |
|---|---|---|---|---|
| `TARS_WAKE_ALWAYS_ON=0` (armed-only; detector never fed, no core on scratch bus) | **1.16 %** | 1.39 | 151 344 → 151 536 KB | 63.9 → 63.4 °C (63.4–63.9) |
| `TARS_WAKE_ALWAYS_ON=1` (spotter fed every block) | **6.63 %** | 7.96 | 152 400 → 152 592 KB | 63.9 → 63.9 °C (63.4–64.5) |

Continuous spotting itself ≈ **5.5 % of one core** (6.63 − 1.16),
consistent with the streaming-push RTF ≈ 0.049 expectation (~5 %).
RSS delta mode-vs-mode ≈ +1 MB (spotter is loaded in both modes);
within-run drift +192 KB both modes. No thermal movement attributable
to always-on over 2 min (ambient/deploy-stack background dominates;
chip 63–64.5 °C throughout, no throttling signs). Run order was
off-then-on; heat carryover would bias *against* the on-run, and none
appeared. Wake hits during the window were not counted (scratch bus
had no core; any hit would only add a 1 s no-feed cooldown, biasing
on-CPU slightly *down*).

## Round-1 review fixes (2026-12-15, hydrogen + subq-savant rounds)

Hydrogen rejected the first pass (2 verified P1s reproduced + 3 P2s);
subq-savant approved with 9 P3s. All 10 fixes landed on TARS-OS `main`
(base `755d2c0`), tests-first (red shown per fix), one commit per fix:

| Fix | Commit | What |
|---|---|---|
| 1 [P1] | `8ffb9bc` | Dynamic always-on sync core→audio: `EntryPointsChanged` effect on every accepted `EntryPointsSet`, `PlayAck.always_on_wake` stamp, enqueue-only broadcast at core start. Audio adopts under lock, loud error if commanded with no detector. Kills the toggle split-brain (deaf-while-state-says-on, and inverse). |
| 2 [P1] | `cc3cc2a` | Audio honours `CancelTimer{ARM_EXPIRY}` (matched by arm_id, turn ignored; detector reset only when not always-on) and arm-expiry in always-on mode clears the arm WITHOUT resetting the detector, so phrases straddling the 3.0 s boundary survive. |
| 3 [P2] | `a758abf` | `REPLAY_VERSION=3`; `_V2_WORLD_KEYS` (45) accepted; v1/v2 migrate FAITHFUL pre-D18 defaults `always_on_wake=False, tap_enabled=True` (corrects choice 3 below: pre-D18 C4 dropped unarmed wakes, it was never "both on"). |
| 4 [P2] | `8eea227` | `main()` seeds entry flags via CoreLoop constructor (deferred parse error so the refusal still hits the JSONL log); no `state.json` write before validation completes (corrects choice 4's ordering). `start()` preserves flags across the boot-world rebuild. |
| 5 [P2] | `c62b659` | Spotter loads pre-clock; with tap disabled a missing/corrupt wake model is exit-2 refusal instead of fail-soft deafness. Tap-enabled fail-soft unchanged. |
| 6 [P3] | `8e02f3a` | `CoreLoop._cancels` ignores turn_id for arm-scoped ARM_EXPIRY cancels; reducer no-op ARM_EXPIRY returns the input world (no spurious state write). |
| 7 [P3] | `d2675c0` | Bus ingress drops `EntryPointsSet`/`ModeSet`; `_inject_tap_now` parity syncs; `_apply_entry_points_now` uses `self._now()`; dead test loop removed. |
| 8 [P3] | `d0070f2` | `World` model_validator refuses both-off; read-only view defaults missing `always_on_wake`→False and loud-errors both-off files; unwired dev `POST /api/tap` → 503. |
| 9 [P3] | `0b10d8a` | Always-on spotter latches off after 3 consecutive push failures (one error log) until audio restart; success resets the streak. |
| 10 [P3] | `86ef4e5` + this section | deployment.md/wake.py prose to D18 shipped shape; this evidence gains the exact measurement script + raw samples. Doctor env-compare check: **skipped by decision** (would need systemctl introspection + a non-systemd path; the dynamic sync makes env divergence a boot-default matter only, and both processes refuse loudly on their own bad env). |

Corrections to choices above: choice 3's replay claim ("both flags
`True`") is superseded by Fix 3; choice 4's `main()` ordering claim by
Fix 4; choice 5's "runtime-toggle limitation" paragraph is **fixed**
by Fix 1 (toggles now sync dynamically, no audio restart). One test
adjustment followed: `test_armed_wake_anchor_and_gate_over_bus` seeds
its core `always_on_wake=False` (`4f5acaf`) because Fix 1's PlayAck
stamp otherwise flips its pre-D18 controller into continuous
spotting; assertions unchanged.

Suites after round-1 fixes: laptop **1251 passed / 3 skipped**
(baseline 1216/3, +35), Pi scratch **1254 passed** (1219 + 35; the 3
laptop skips run on Pi), `mypy` strict clean (21 files), `ruff check .`
clean — both platforms. Round-2 reviews cover these fixes only.

### Measurement re-run (round-1 code, same method, script retained)

Exact procedure (script: `~/tars-os-test/run/d18_measure.py` on the Pi;
raw JSON: `~/tars-os-test/run/d18-measure-results.json`):

```bash
# sync scratch (model-dir excludes mandatory)
rsync -az --delete --exclude='.venv' --exclude='__pycache__' --exclude='.git' \
  --exclude='.*cache' --exclude='models/sherpa-onnx-whisper-base.en' \
  --exclude='models/campplus-en' ./ stefano@192.168.254.156:~/tars-os-test/
# per mode (script sets: TARS_BUS_SOCK=~/tars-os-test/run/bus.sock,
# TARS_AUDIO_SHM_NAME=tars-d18-measure, TARS_AUDIO_EPOCH_FILE/TARS_STATE_FILE
# under run/, TARS_STT_MODEL_DIR=TARS_SPK_MODEL_DIR=/nonexistent-d18,
# TARS_TAP_ENABLED=1, TARS_WAKE_ALWAYS_ON=<0|1>; launches
# `python -m tarsos.audio`, 20 s warmup, samples /proc/<pid>/stat
# utime+stime (100 Hz), VmRSS, thermal_zone0 every 15 s for 120 s)
ssh stefano@192.168.254.156 'timeout 420 ~/tars-os-test/.venv/bin/python \
  ~/tars-os-test/run/d18_measure.py 0 1'
```

| Mode | % of one core | CPU-s / 120 s | RSS start→end | Temps °C every 15 s (9 samples) |
|---|---|---|---|---|
| `TARS_WAKE_ALWAYS_ON=0` (re-run) | **1.18 %** | 1.41 | 151 376 → 151 552 KB | 63.4, 64.5, 63.4, 62.8, 62.8, 63.9, 63.4, 62.2, 63.4 |
| `TARS_WAKE_ALWAYS_ON=1` (re-run) | **3.39 %** | 4.07 | 152 304 → 152 496 KB | 62.8, 63.9, 62.8, 63.9, 63.9, 63.9, 62.8, 64.5, 64.5 |

Armed-only baseline reproduced (1.18 % vs original 1.16 %); this run's
spotting delta is ≈2.2 % of one core vs ≈5.5 % in the original run.
The on-mode difference is NOT attributed (ambient/deploy-stack
background, possible wake-hit cooldowns, governor state all vary;
method identical, spotter-ready verified in both logs, deployed
stack `active` throughout). Either way spotting is a few % of one
core with no thermal movement beyond the background range
(62.2–64.5 °C both runs) and ~flat RSS. Original run's per-15 s
samples were recorded only as start/end + range in the table above;
this re-run retains the full series in the JSON on the Pi.

## Open / NOT claimed

- **Owner-present gates (D18/P3) not done**: ≥100 owner attempts per
  condition, 100–200 natural confusers, ≈30 h negative soak. No
  "gate met" claim. Known carried-over facts: detector is
  level-sensitive (normal voice hits; loud/clipped misses — M2 live
  evidence), and always-on wake bypasses the addressee gate by
  design (anyone saying the phrase starts a turn) — owner-accepted
  in D18.
- Not deployed; needs 2/2 review then the usual deploy+doctor path.
- `memory.py`, `gate.py`, `tts*`, `stt`, `wake`, `speaker`, `llm`
  untouched (audio change is controller pump + main wiring only;
  `wake.py` spotter itself unchanged).

## Round 2/3 outcome and deploy (2026-12-15)

Round 2: Hydrogen REJECTED (2 new P2: arm-expiry fell into the armed-hit path, bypassing
cooldown/latch; `CoreLoop.start()` connect-sync a dead no-op since `_accept_loop` had not run)
+ 1 P3; subq APPROVED with 1 P3 (toggle-off→on spliced pre-gap mel frames). Round-2 fixes
`9b8c82f`, `ab56045`, `998bfa7`, `a696a19` (+ orchestrator docstring tidy `3c2be6d`):
expired-arm clear before the armed branch; `BusServer.on_connect` per-client `EntryPointsChanged`
replay (dead start broadcast removed); `_set_always_on_locked` resets detector + clears cooldown on
an actual change when unarmed (transition-only error log); `_inject_tap_now` via `_now_ms()`;
unit/STATE prose. Round 3: **both APPROVED** (all reds reproduced on parent `4f5acaf`), no new
defects; subq noted one unreproduced timing flake (`test_core_and_audio_bus_integration`, passed
in isolation and two later full runs). Suites: laptop **1261 passed / 3 skipped**, Pi scratch
**1264 passed**, mypy strict 21 files, ruff clean.

**Deployed** `3c2be6d` (D18 + M3 P1) to `~/TARS-OS`; units/drop-ins copied; `daemon-reload` +
restart `tars-tts tars-audio tars-core`. Verified on the robot: `state.json` and
`/api/state` show `always_on_wake: true, tap_enabled: true`; audio logs
`entry points: always_on_wake=True tap_enabled=True`, spotter ready, `epoch=18
always_on_wake=True tap_enabled=True`; doctor **9/9 PASS**; live authenticated API:
`POST /api/entry {false,false}` → **422**, no-op `{true,true}` → 200, `POST /api/tap` → 200
`{"injected": true, "tap_enabled": true}` with `turn_id` advancing and returning to IDLE.
**NOT verified live:** a voice-triggered unarmed wake — the owner-present gates remain open.

### Correction: the retained `~/tars-os-test/run/` artifacts were lost

The earlier note that the measurement script and raw JSON were retained at
`~/tars-os-test/run/d18_measure.py` and `d18-measure-results.json` is no longer true: the
orchestrator's verifying `rsync --delete` to `~/tars-os-test` (the `run/` directory lives inside
the sync target and was not excluded) deleted them on 2026-12-15. The numbers in the table above
stand. `d18_measure.py` now lives in this archive (reconstructed from the documented procedure —
**not byte-identical** to the lost original) and was re-run on the final D18 tree on the Pi with
output retained at `~/tars-spike/d18/` (outside any rsync target) and in `d18-measure-results.json`
here:

| Mode | % of one core | CPU-s / 120 s | RSS start→end | Temps °C every 15 s |
|---|---|---|---|---|
| `TARS_WAKE_ALWAYS_ON=0` (final tree) | **1.21 %** | 1.45 | 151 360 → 151 536 KB | 61.7, 60.6, 61.1, 61.7, 61.7, 61.1, 61.1, 61.7 |
| `TARS_WAKE_ALWAYS_ON=1` (final tree) | **3.42 %** | 4.10 | 152 288 → 152 480 KB | 62.2, 62.8, 62.8, 61.7, 61.7, 61.1, 62.2, 61.7 |

Third run reproduces the round-1 re-run (1.18 % / 3.39 %); the original run's 6.63 % on-mode figure
remains unattributed (background stack differed — the run above had the deployed stack active).
Either way continuous spotting costs ≈2–5 % of one core with flat RSS and no thermal movement.
