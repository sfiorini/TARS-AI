# M1 closure — round 2 delta, antigravity/gemini-4-hydrogen (thought_level xhigh)

Scope: fixes only, `42ea30a..0305e82`.

- **F1 FIXED** — all server-side closes via `BusServer._teardown_client` (closed-guarded),
  `_cancel_fd_waiters` before `sock.close()` (b94737e); test locks cancellation-before-close
  contract (EBADF not stale-waiter resolution) and fd-reuse delivery.
- **F2 FIXED** — `broadcast` delegates to synchronous `enqueue`, per-client bounded 64 queues,
  `_writer_loop` tears down only the slow/failing client on `QueueFull`/`OSError` (⊃ TimeoutError).
- **F3 FIXED** — `_apply_effects` enqueues synchronously; `_broadcast_tasks` removed from `stop`.
- **F4 FIXED** — `stop` skips teardown unless `_owns_logging`; `main` catches BaseException minus
  KI/GE and forces teardown in `finally`; `serve_core` raises on cancelled/early-exit `server_task`.
- **F5 FIXED** — `create_app` refuses half-wired and unwired writable; read_only preserved.
- **F6** cleanups introduce no new defects. Residual notes accepted as design.

No new defects found. Reviewer observed on 0305e82: 544 passed/2 skipped, mypy strict clean, ruff clean.
**SIGN-OFF: APPROVED**
