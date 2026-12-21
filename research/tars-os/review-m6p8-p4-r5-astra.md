# M6 P8 P4 R5 delta — gpt-6.3-astra (medium): APPROVED

Scope: `git diff e68ff2a..f75beea` (commits `2f7f187` + `f75beea`) in worktree
`~/.t3/worktrees/TARS-OS/m6-p8-p4-voice`, branch `codex/m6-p8-p4-voice`.

- **R3 P0 (generic maintenance `run` bypassed the core start commitment) — resolved.**
  `command == "run"` with `operation: VOICE_PLAY` is rejected at dispatch, and the shared `_run`
  boundary requires an opaque one-use `voice_start_invocation_token` minted only inside
  `_voice_start` after the core commitment is consumed, matched against
  `prepared.core_start_invocation_token` under the owner lock and cleared on consumption.
- **R4 P1 (concurrent generic `run` raced the authorized start and faulted an active movement) —
  resolved.** Barrier regression pauses the authorized start post-consumption, attempts both the
  dispatch and the direct `_run` path, and confirms the authorized start reaches `running` with a
  burst and no owner fault.
- **R3 P1 (expired pre-run requests could start before the watchdog) — resolved.** Absolute
  `voice_expires_at + VOICE_START_GRACE_S` deadline enforced under the same lock that consumes the
  arm grant; the abandonment watchdog takes the same lock (no accept-vs-watchdog TOCTOU).
- **R3 P1 (core reconciliation attribution) — resolved.** Progress/terminal states accepted only
  when session, boot, `VOICE_PLAY` and request id all match; mismatch faults the voice conversation
  without aborting the unrelated owner operation.
- Pi virtual-clock change is confined to the test fixture; no product deadline or guard relaxed.

Astra independently verified 10 focused simulated tests and a clean `git diff --check`; no residual
or new in-scope defects.

SIGN-OFF: APPROVED
