# TARS-AI — project memory

This repository is the **evidence archive** for the TARS-OS rewrite. It is not the product.
Product code lives in `~/Projects/TARS-OS`.

- **`research/tars-os/DECISIONS.md`** — the authoritative constraint and decision log (D1–D13). Read it
  before acting on anything TARS-related.
- **`research/tars-os/S1-evidence.md`, `S2-evidence.md`, `S4-evidence.md`** — what was measured on the
  real robot, including **CORRECTIONS** sections that retract earlier claims. A retraction there is
  final; do not resurrect the retracted number.
- **`research/tars-os/review-*.md`** — every review round, including the findings that were rejected and
  why. This is the record of *why* the code looks the way it does.
- **`research/tars-os/wakeword/`** — the wake-word experiments and the audit artifacts.

Do not treat the fork's `src/` as a design reference: it is the thing being replaced, and its module
code must never be copied into TARS-OS. Its `ai_plan/` directory holds postmortems of specific bugs
(stuck-listening, barge-in reverts) which remain useful as failure evidence.

Global working rules are in `~/.pi/agent/AGENTS.md`.

## Resuming TARS-OS work
Single starting point: `~/Projects/TARS-OS/docs/STATE.md` (milestone status, crew/models, verify/deploy
commands, robot layout, queue, open items). Decisions: `research/tars-os/DECISIONS.md` (D1–D18).
Evidence/reviews: `research/tars-os/*`.
