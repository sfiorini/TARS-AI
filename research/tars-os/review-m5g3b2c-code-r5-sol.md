# M5-G3b part 2c code review R5 (Sol)

[P2] An earlier startup can erase the restart’s shutdown request. I stopped a core while its memory open was blocked, restarted it, and let the first startup finish while the second was warming up. The first startup cleared `_startup_request`, so the next `stop()` missed the second startup. The second startup then opened the bus and sent `READY=1` after `STOPPING=1`. Clear the request only if it still belongs to the startup doing the cleanup, and add a regression test for this sequence. [core.py:1308](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/core.py:1308)

[P2] Startup tests A–C miss a bus that opens briefly during shutdown. All three passed when I moved the abort check just after `BusServer.start()`. `serve_core` closed the bus before the tests inspected it. Record calls to `BusServer.start()` and assert there were none. [test_m5g3b2c_startup.py:95](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b2c_startup.py:95)

Five focused test files passed at `2c006b7` in local simulation. Against the parent, A–C and E–F failed as expected, while D and G passed. The worker reuse test caught a replacement thread with the same recycled ID, and K2 caught a repeated fault. The deployment guide correctly puts the speaking-turn check before `busy`.

SIGN-OFF: REJECTED — A restart can lose its shutdown request, and tests A–C miss a transient bus open.
