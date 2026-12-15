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
