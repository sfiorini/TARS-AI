# M1 closure — round 1 review, opencode/deepseek-v4.1-flash-free (variant high)

Scope: `fdcc395..42ea30a` (G1 web wiring, G2 logging, G3 effect broadcast, G4 timer).
Reviewer spot-checked: 533 passed / 2 skipped, mypy strict clean, ruff clean; ingress still
decodes `Event` only (client-sent effect frame dropped as unknown).

Verdict: **APPROVED** — no P0–P2. Seven P3 notes:

1. **[P3] `serve_core` bind failure bypasses the generic failure record.** uvicorn
   `sys.exit(3)` inside `server.serve()` surfaces as `CancelledError`; `BaseException` skips
   `main`'s `except Exception`, so the generic `tars-core failed` record is lost (uvicorn's own
   ERROR record is written; exit code 3; `Restart=on-failure` still fires). Verified by probe.
   Fix: treat `server_task.cancelled()` as a failure, or catch `BaseException` except
   KeyboardInterrupt/GeneratorExit.
2. **[P3] `create_app` unwired fallback still reachable as a library footgun.** Production paths
   (`web.run` read-only, `core.build_web_app` wired) confirmed clean; only tests use unwired.
   Suggestion: require `mode_source`+`mode_sink` or an explicit `dev_unwired=True`.
3. **[P3] Broadcast ordering across effect batches not serialized.** One task per batch, per-client
   lock only prevents frame interleaving. No impact while M1 has ~1 effect; a contract question
   for M2.
4. **[P3] Oversized effect frame drops all clients as "dead".** `ValueError` from `_send_frame`
   (frame > 64 KiB) is caught in the dead-client branch. Should reject/drop the effect before the
   per-client loop; close clients on `OSError` only.
5. **[P3] Standalone read-only still requires token + origin, undocumented.** `create_app` rejects
   empty token/origin even when `read_only`.
6. **[P3] `main()` aborts the core on web-config errors** (token set, origin missing; bad port;
   non-loopback host). Fail-closed, probably intentional — document it as fatal.
7. **[P3] `_configured_handlers` is module-global**; two concurrent in-process cores would let the
   first's teardown reset root level after the second configured. Not reachable in the service.
