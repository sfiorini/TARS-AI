# M1 closure — round 2 delta, opencode/deepseek-v4.1-flash-free (variant high)

Scope: fixes only, `42ea30a..0305e82`.

- F1 FIXED — single `_teardown_client()`: `closed` flag, discard from `_clients`,
  `_cancel_fd_waiters()` **before** `sock.close()`, cancels writer unless caller; used by
  enqueue queue-full, writer OSError, `_handle_conn` finally, `stop()`. No other close path remains.
- F2 FIXED — `enqueue()` is `put_nowait` on a bounded 64 FIFO, never awaits a socket; one writer
  task per client. Residuals judged non-blocking (trickling client is bounded in memory and
  cancelled on stop; >64 burst drop is accepted design, Tap ≈ 8).
- F3 FIXED — `_apply_effects` calls `bus.enqueue(e)` synchronously in iteration order;
  `_broadcast_tasks`/`_broadcast_effects` removed.
- F4 FIXED — `_owns_logging`; `main()` forces teardown in `finally` after logging; catches
  `BaseException` minus KI/GE; inner `SystemExit(1)` refusals outside that handler; bind-conflict
  and post-start failure both land `tars-core failed` in JSONL.
- F5 FIXED — writable `create_app` refuses xor and neither (unless `allow_unwired_local`);
  read-only unchanged; both production callers valid.
- F6 FIXED — oversize checked/logged in `enqueue()` before client loop (returns 0, closes nobody);
  `state_dir()` feeds defaults with `TARS_STATE_FILE` winning; `_CoreContextFilter` snapshots
  `world` once; `serve_core` try begins immediately after `await core.start()`.

New defects introduced by fixes: none found.
**SIGN-OFF: APPROVED**
