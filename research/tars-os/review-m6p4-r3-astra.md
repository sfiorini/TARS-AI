# M6 P4 R3 delta — gpt-6.3-astra (medium): REJECTED (1 P1, 1 P2)
P1 serve_servo shutdown race: stop observed/task cancelled before propagate_stop resumes; cancels
tasks and awaits receiver cleanup before servo_loop.stop(); verified 5 bursts after stop observed
(180ms receiver cleanup) and on direct cancellation. Fix call servo_loop.stop() immediately at
finally entry before notify/cancel/awaits; regressions for both paths.
P2 unexpected async throttle probe exceptions (RuntimeError) swallowed; _running cleared, flags
unchanged → 3 stage bursts faulted=False. Fix catch Exception → traceback + unverifiable latch
before clearing _running; keep OSError no-fault/ThrottleProbeTimeout fail-safe; executor-backed test.
