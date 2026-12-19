# M6 P4 R4 delta — qwen4-max: APPROVED
Scope 1b2c72a..12d45b3 (7 files +254/-11): serve_servo finally calls servo_loop.stop() first
before notify/cancel/awaits (test pins slow-receiver-cleanup + task-cancel paths; mutation
killed); ThrottlePoller catches unexpected Exception → log.exception + probe_timeout latch
before _running clears; OSError no longer clears prior latch; executor-backed tests; mutations
killed. Full suite 2984/7, focused 111, mypy 41, ruff clean.
