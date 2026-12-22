# M5-G amendment A3 re-review — Reviewer 2 (codex / gpt-6.2-sol, medium)

Scope: `cbca52c..11cfc2c`, plan only. Condensed by the orchestrator. Other A2 findings resolved; representative sequences
for all eight slots total 5.53-21.25 s of deadlines.

- **[P1] Nominal-step caps can exceed the live speed limit** / the limiter moves v x 20 ms per write even when writes
  are closer together (10 ms cadence, or a delayed write followed by an on-time one). / motion.py:1118,
  servo.py:1013, 1348 / Bound by elapsed time between committed outputs, or enforce a minimum output interval. / Verified

SIGN-OFF: REJECTED — A3 must bound commanded speed across actual PWM write intervals, including short intervals after a delayed write.
