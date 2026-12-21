# M6 P8 P4 R3 delta — gpt-6.3-astra (medium): REJECTED

Scope: `git diff cebdbab..e68ff2a` (R2 fixes), worktree
`~/.t3/worktrees/TARS-OS/m6-p8-p4-voice-r2`. Review only; no code or docs
were edited.

## Findings

- **[P0] Generic maintenance `run` bypasses the core start commitment** —
  `src/tarsos/maintenance_owner.py:223-224`, `1017-1036`, `1126-1132`. With
  maintenance enabled, a bounded simulated probe executed
  `voice_play -> voice_accept -> run` with an empty start-commitment store.
  The owner returned `running` and `SimPca9685Transport` recorded a burst.
  Generic `run` enters `_run` directly and bypasses the commitment consumption
  in `_voice_start`. **Verified.** Recommendation: reject `VOICE_PLAY` through
  generic `run` and enforce consumed start authorization at the shared
  execution boundary.

- **[P1] Expired pre-run requests can start before the watchdog executes** —
  `src/tarsos/maintenance_owner.py:577-588`, `603-634`, `1163-1199`. A bounded
  virtual-clock probe advanced owner time to 4.1 seconds against a 4.0-second
  expiry including grace. With fresh monitoring and a valid commitment,
  `voice_start` returned `running` and produced a simulated burst. Run
  acceptance cancels the watchdog without checking the deadline synchronously.
  **Verified.** Recommendation: check the absolute start deadline under the
  owner lock immediately before consuming the grant and transitioning to
  running; retain the watchdog for abandoned requests.

- **[P1] Reconciliation attributes unrelated owner results to accepted voice
  requests** — `src/tarsos/core.py:2961-2985`. `_watch_voice_movement` computes
  `matching` but uses uncorrelated owner state to establish progress or
  completion. A bounded probe supplied correlated accepted health followed by
  a replacement owner reporting an unrelated completed `TEST_PLAY`, with
  different session, boot, and request IDs. Core marked the original voice
  movement `completed`. An unrelated running operation likewise reset the
  progress timeout. **Verified.** Recommendation: require matching identity
  before accepting progress or terminal results; treat mismatched ownership as
  lost correlation and follow bounded fault reconciliation.

SIGN-OFF: REJECTED — Generic maintenance execution still bypasses core start
authorization, and the new expiry and reconciliation paths admit late starts
and unrelated completion results.
