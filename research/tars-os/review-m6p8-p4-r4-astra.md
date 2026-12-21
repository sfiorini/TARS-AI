# M6 P8 P4 R4 delta — gpt-6.3-astra (medium): REJECTED

Scope: `git diff e68ff2a..2f7f187`, worktree
`~/.t3/worktrees/TARS-OS/m6-p8-p4-voice-r2`. Review only; no code or docs
were edited.

## Findings

- **[P1] Generic `run` can race the authorized voice start and fault an active
  movement** — `src/tarsos/maintenance_owner.py:570-580`, `1184-1188`. The
  consumed-commitment flag authorizes any concurrent `_run` caller for the
  prepared operation. A bounded simulated probe paused the legitimate
  `voice_start` immediately after commitment consumption. Generic maintenance
  `run` then returned `running` and produced a simulated burst. Resuming the
  legitimate caller raised `no prepared one-use arming token is available`,
  triggering failed-start cleanup and leaving the owner faulted and disarmed.
  The new regression exercises only the interval before commitment consumption.
  **Verified.** Recommendation: reject voice operations through generic `run`
  and bind the shared execution boundary to the specific invocation that
  consumed the commitment. Add a deterministic concurrent-start regression.

The deadline and reconciliation findings are closed. All four new regression
cases passed independently.

SIGN-OFF: REJECTED — A concurrent generic maintenance request can still race
the authorized start and interrupt an active voice movement.
