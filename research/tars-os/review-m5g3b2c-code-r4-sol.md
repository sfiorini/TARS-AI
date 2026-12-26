# M5-G3b part 2c code review R4 (Sol)

[P2] A service shutdown request during warm-up still lets core announce readiness. With the catalog listing blocked, setting the shutdown event left `serve_core` waiting. At the timeout, core opened the bus and emitted `READY=1` followed by `STOPPING=1`. Make the service shutdown event end the startup wait before the bus opens, and test through `serve_core`. [core.py:4573](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/core.py:4573)

[P2] The worker reuse test passes when the second cue runs on a replacement thread. I stopped the first thread and started another before the second cue. macOS recycled the identifier, and both the identifier and thread-count assertions passed. Capture `threading.current_thread()` for each cue and compare the objects with `is`. [test_m5g3b2c_worker_threads.py:112](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b2c_worker_threads.py:112)

[P3] Starting the same `CoreLoop` after `stop()` now returns without opening the bus. I reproduced this at `22da244` and confirmed that the equivalent sequence opened the bus with the prior startup methods. Track cancellation for the current startup separately from the persistent memory shutdown event. [core.py:1282](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/core.py:1282)

[P3] The deployment guide overstates `busy`. A cue for a non-speaking turn is refused at receipt even while the worker is occupied. State that the speaking-turn check comes before the worker’s busy check. [deployment.md:1966](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/docs/deployment.md:1966)

All six focused test files passed locally in simulation, including the producer outcome table. Restoring the `84e0c59` methods in memory reproduced the expected failures for late no-write refusal, K2 and K17 partial-write warnings, and warm-up ordering. The checkout stayed clean.

SIGN-OFF: REJECTED — The service can announce readiness after shutdown is requested, and the worker reuse test accepts a replacement thread.
