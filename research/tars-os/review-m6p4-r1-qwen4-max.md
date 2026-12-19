# M6 P4 R1 — qwen4-max: REJECTED (1 P1, 2 P2, 2 P3)
P1 throttle historical bits: _vcgencmd_throttled treats any nonzero as fault; robot steady-state
0xe0000 (sticky historical bits 17–19, current clear) faults ~1 s after every start → endless
energise-fault-restart. Fix mask current bits & 0xF; tests.
P2 faulted/dead loop never ends serve_servo (await stop.wait() only manual stop; faulted-exit
unreachable; zombie window; start-limit never trips). Signal loop exit, set stop, return faulted,
fast exit; watchdog backstop for wedged thread.
P2 bus receiver never reconnects: BusClient caches closed _conn; EOF/OSError retry same client =
deaf forever while watchdog healthy. Mirror audio/tts: close + fresh BusClient; release gestures
on connection loss; server-restart integration test.
P3 unbounded audit lists (applied/refused clips/emotions) → bounded deque/counters.
P3 optional INA260 runtime OSError not caught by ServoLoop._step (only ServoFault) → kills loop on
transient I2C error; unwire/count-and-unwire after N OSError; keep ServoFault fatal.
Verified: sample_dt units correct, clock extraction clean, import graph free of numpy/onnx.
