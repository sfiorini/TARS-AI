# M5-G amendment A4 re-review — Reviewer 2 (codex / gpt-6.2-sol, medium)

Scope: `11cfc2c..7636f74`, plan only. Condensed by the orchestrator. Both A3 findings resolved.

- **[P2] The production-path test misses sustained write latency** / recurring 1 ms writes can skip every other tick
  (40 ms), and dwell advances only on observed frames. / servo.py:1075, maintenance.py:395 / Add a fake-clock case
  with recurring latency and a tight deadline; watchdog, lease and sensors stay on schedule. / Verified mechanism

SIGN-OFF: APPROVED
