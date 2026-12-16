# D18 entry points — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope: D18 commits 1ec625e..755d2c0 (excl. 7d0606b/81efa05). Local: 1216/3 skipped, mypy 21 files,
ruff clean. **SIGN-OFF: REJECTED** — 2 P1, 3 P2, 3 P3.

## Findings
- **[P1] Runtime `/api/entry` toggle-on creates split-brain that can leave both entry points dead.**
  audio sets `_always_on_wake` once from env; EntryPointsSet emits no effect to audio. Boot with
  TARS_WAKE_ALWAYS_ON=0, TAP=1 → POST /api/entry {always_on_wake:true, tap_enabled:false} → 200,
  state true, core disables Tap, audio keeps always_on=False, never unarmed-wakes → robot deaf
  while claiming always_on_wake true. Inverse: audio keeps spotting (5.5% CPU) sending unarmed hits
  core drops. Fix: propagate always_on_wake dynamically core→audio (effect from EntryPointsSet,
  synced on PlayAck/bus connect/state) under _lock; fail closed if no WakeDetector loaded.
- **[P1] AudioController ignores CancelTimer(ARM_EXPIRY) and wipes detector at expiry, dropping valid
  always-on wakes.** (1) tap-disable emits CancelTimer(ARM_EXPIRY) (broadcast); audio has no
  CancelTimer handler → for remaining 3 s emits numbered WakeDetected(arm_id=cancelled) which
  reducer drops though always_on true. (2) arm deadline expiry calls _disarm_locked() →
  detector.reset() wiping up to 5.12 s mel + dropping one block even when always_on true (phrase
  straddling 3.0 s boundary loses prefix+end). Fix: handle CancelTimer ARM_EXPIRY in audio
  (match arm_id None or equal; don't match turn_id), reset detector only if not always_on; on
  expiry with always_on clear _arm_id/_arm_deadline without reset and fall through.
- **[P2] replay.py added 2 World fields without bumping REPLAY_VERSION** — pre-D18 v2 logs (45 keys)
  fail ReplayHeaderError. Fix: REPLAY_VERSION=3, _V2_WORLD_KEYS = V1 | {boot_generation}, accept
  (1,2,3), v2 migration supplies always_on/tap = True, v2 migration test.
- **[P2] core.main() writes state.json via apply_entry_points() before startup validation** — if
  secrets/LLM/web refuse afterwards, state.json was already overwritten (IDLE, boot ""). Fix: seed
  core.world flags without _write_state().
- **[P2] audio fails soft on missing/corrupt wake model even when tap disabled** — always_on=1,
  tap=0 + missing TARS_WAKE_MODEL → logs "tap-to-talk unaffected" and serves deaf. Fix: if not
  tap_enabled and OwnerSpotter fails → startup refusal (SystemExit 2, clock cleanup) / validate
  before clock creation.
- **[P3] CoreLoop._cancels misses ARM_EXPIRY cancellation after turn_id advances** → timer stays,
  fires later, _on_timer returns new snapshot on no-op → spurious state.json write. Fix: ignore
  turn_id for ARM_EXPIRY with arm_id (F11 arm scoping); return w_in on no-op.
- **[P3] EntryPointsSet not dropped on bus ingress** (and ModeSet not) — any same-UID bus client
  reading boot_generation can mutate flags; `_inject_tap_now` skips watchdog/live-turn sync and uses
  monotonic not self._now(); missing tests (CoreLoop.start with generation_file + off flags,
  core.main non-strict value, dead loop lines 325-326).
- **[P3] Stale pre-D18 prose in docs/deployment.md (armed window only, always-on not shipped) +
  wake.py docstring; D18-evidence.md lacks exact measurement command/raw samples.**

## Adjudications
409/422 OK. "toggle-on needs restart" limitation REJECTED as-is (P1 #1/#2). Hardware caveats
acceptable for isolated idle spotting delta only; insufficient for combined thermal headroom or
false-accept data. Owner gates honestly unclaimed. EntryPointsSet boot-fencing vs ModeSet and bus
ingress incomplete.
