# M6 P4 R1 — gpt-6.3-astra (medium): REJECTED (5 P1, 3 P2, 1 P3)
P1 safety faults auto re-energise: loop thread dies clean-stop but serve loops/wait/restart
re-energises; RestartPreventExitStatus for safety faults; pre-energise sensor check.
P1 stop during startup: ServoLoop.run checks _stop only after full power sequence; SIGTERM mid-init
still energises remaining stages; check before init, before each burst, after waits; tests.
P1 bus permanently lost after core restart (same as qwen P2).
P1 PCA9685 ownership unenforced + doctor non-atomic separate pointer-write/read races; need
process-lifetime ownership lock + combined atomic register reads; coordinate doctor probe;
competing-owner/interleaved tests.
P1 get_throttled historical bits (same as qwen P1).
P2 missing-chip retries don't hit start limit (default 5/10s window); set explicit
StartLimitIntervalSec/Burst; pin tests.
P2 unbounded per-frame driver "burst" history (33 MiB/day) + runtime applied/refused lists;
counters/bounded deques; long virtual-clock bounded storage test.
P2 READY + first watchdog accept frame 0/uninitialised/dead loop; readiness handshake from first
completed frame; propagate startup exceptions; tests.
P2 join timeout clean-stop failure returns success (daemon thread persists, exit 0, restarted not);
treat join timeout as fault; single-thread ownership; blocked transport test.
P3 gesture trigger log records round-robin clip before clause override; record final clip; assert.
