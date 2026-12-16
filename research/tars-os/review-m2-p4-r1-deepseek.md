# M2 P4 (wake/gate/anchor) — round 1 review, opencode/deepseek-v4.1-flash-free (variant high)

Scope `d4f09d6..17c7cc5`. Verified: 875/2 skipped, mypy 16 files, ruff clean; wake-tars.npz sha256
matches and is byte-identical to the S5 spot.npz.
**SIGN-OFF: APPROVED** (no P0/P1; claim/coverage/wording gaps + one dead producer path).

## Findings
- **[P2] No live acoustic verification of the wake path** — exit met via injected/recorded audio;
  live speaker playback 0/2; recorded-clip hits are held-out to the committed artifact. Recommend
  one live human utterance through the real pipeline before P5/always-on.
- **[P2] `EndpointProvider` interface contradicts design §1.4** — implemented `feed(probability) ->
  EndpointSignal` vs design `is_complete(pcm, voiced_ms)`; the "Smart Turn swaps behind this
  interface without a controller change" claim is false as written (Smart Turn is a PCM-segment
  classifier). Fix the wording, or widen the interface.
- **[P2] "Smart Turn registered non-default"** is really "name reserved, startup-refused" — no
  provider object exists. Wording fix.
- **[P3] Audio `AnchorCleared` producer unobservable by the reducer** — `_abort` nulls session_id
  before the effect returns; reducer drops it as provenance-None; reducer clears anchor state
  itself. Dead path or add an admittable test.
- **[P3] Multi-turn same-session anchor version continuity** not covered end-to-end (audio
  `_anchor_counter` ↔ reducer minting on `WINDOW_EXPIRED`).
- **[P3] `read_state_turn_id` blocking file I/O per wake hit** on the capture thread; the
  `WakeDetected.turn_id` it fills is ignored by `_stale_drop`.

## Deviations
Injected audio, speaker playback 0/2, streaming push 16× slower (armed only, OK), anchor marker
(OK), GateResult past deadline (OK, consequence noted), enrolment quality (OK), deploy before
review (process violation, gate future packages).
