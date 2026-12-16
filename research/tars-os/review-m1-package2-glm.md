# Round-1 review — M1 package 2 (bus + replay), GLM-5.4, at `c20a85b`

Baseline reproduced: 233 passed + 1 skip (SEQPACKET unavailable on the reviewer's machine, so SEQPACKET
claims are labelled inferred).

**SIGN-OFF: REJECTED** — two verified P1s.

## P1 — concurrent `send()` on one `BusClient` interleaves frames and loses events (stream path)
`loop.sock_sendall` is one coroutine looping on `send()`; concurrent callers interleave at every `EAGAIN`.
The server sees a corrupt length prefix, logs "oversized", and closes — dropping everything queued behind
it, while the sender hangs with no error.
Probe: 2 tasks × 300 events on one client → **586 of 600 received, then timeout**.

## P1 — `_wait_ready` orphans the first of two waiters on one fd
`add_writer(fd, cb)` **replaces** the existing callback, so the first coroutine's future never resolves:
permanent hang, no log line, no timeout. Same root cause: concurrent use of one socket.

**One fix for both:** an `asyncio.Lock` per `BusClient` serialising `send_raw`/`send`.

## P1 — replay from the file alone reproduces the WRONG end state
`replay_events(path)` defaults to `World()`, but the initial world is never recorded.
Probe: live session from `World(known_names={"Alex"})` ended `IDLE`; replay returned `THINKING`; with the
correct initial world it returned `IDLE`. This contradicts the module's whole purpose.
**Fix:** first-line header record with schema `version` + initial `World`; consume it; fail loudly without it.

## P2s
- `_HANDLE_EOF_ERRORS` widened to the whole `_handle_conn` body, so a `BrokenPipeError` raised *inside*
  `on_event` is swallowed as peer teardown — no log, event lost. Narrow the catch to the recv call.
- **The stream fallback is silent (DEBUG) and nothing prevents a Pi running it in production.** Add
  `require_seqpacket`; log at WARNING; have `tars-doctor` assert the transport.
- Replay skips malformed lines with no accounting: one truncated character flipped the end state from
  `THINKING` to `LISTENING` and effects 56 → 33, with no signal to the caller. Return drop counts;
  validate `now`.

## P3s
`SOCK_STREAM` closes on oversize while SEQPACKET continues (a laptop test asserts the wrong thing);
an existing `0777` parent directory is accepted with no warning, allowing socket unlink-and-rebind
(no `SO_PEERCRED` check); the event registry is frozen at import so a future cross-module event encodes
but never decodes; `Recorder` never `fsync`s and has no session boundary.

**Verified clean:** frame reassembly across split chunks; truncated frame distinguished from EOF;
zero-length frame distinguishable; non-socket at path refused; dangling symlink refused; `stop()`
cancels handlers cleanly, idempotent, restartable, no fd leak across 40 sequential connections;
handler exceptions retrieved without "never retrieved" noise.
