# Code review A11 R2 (Sol)

[P3] docs/limitations.md:76 — “Every live reply” overstates the filter’s scope. A persona query can send a fixed reply before `_run_turn` constructs the filter. Change this to “every live LLM reply.”

The deployment docs now require a new acceptance run when models behind an unchanged route change and identify the current fallback as unqualified under A7. L49 records the G3a wiring and the A11 acceptance results.

SIGN-OFF: APPROVED — Both round-one findings are resolved, with one non-blocking wording correction.
