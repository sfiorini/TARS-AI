# M5-G amendment A2 re-review — Reviewer 1 (claudeAgent / claude-sonnet-5-6, medium)

Scope: `b4044bb..cbca52c`, plan only. Condensed by the orchestrator. Reviewer simulated with the real compiler, runner
and limiter in a scratch copy; no repo tests or hardware. All A1 findings resolved or accepted, bar residuals below.

- **[P1] The validator rejects the generated prefix recovery it must check** / recovery phases have no duration, so
  joints run at v_max (height 3.05/s, swing 2.9-3.4, forearm 4.34, hand 6.1), and a group phase moves 2-3 arm
  joints together. / maintenance.py:595-628, 672 / Timed, one joint at a time, then swing, then height. / High
- **[P2] <=12 s does not guarantee the 30 s lease** / one_arm deadline sums 22.4-31.8 s without dwells, 32-46 s
  with. / maintenance.py:544 / Check the budget in G2. / High
- **[P3] Amplitude more than ~2% from 1.0 disables `one_arm`** / document. / High
- **[P3] Per-tick speed is distorted by count steps** / define the measurement. / Medium

SIGN-OFF: REJECTED — the generated prefix recovery breaks the new speed cap and the one-arm-joint rule, so the validator as specified would refuse the `talk_*` sequences it must load.
