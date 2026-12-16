# Astra delta round 2 + package 1 confirmation, at `4685bc6`

Independently reproduced 257/1-skip on macOS and 258 on the Pi, clean mypy and Ruff; all 18 source,
test and config hashes matched on the Pi.

## SIGN-OFF package 1: APPROVED
Every item confirmed, including an independent differential against `b565e58` across **56,686 probes and
3,556 state combinations: 23,023 newly accepted, zero newly dropped**. GLM's conclusion stands; its exact
sampling procedure was unavailable so these figures are Astra's own matrix. The watermark mutant kills
exactly 1 failure / 158 passes.

## SIGN-OFF package 2: REJECTED — three P1s, all introduced by the fix pass

### P1 — queued operations reopen a closed connection (3/3 on the Pi)
With one send blocked by backpressure, queue a second `send(Tap(101))`, then `close()`:

| | `c20a85b` | `4685bc6` |
|---|---|---|
| First send | pending | `EBADF` |
| Queued send | pending | **succeeded** |
| Connections | 1 | **2** |
| Delivered after close | none | **Tap(101)** |

Two queued reads behave the same way; the first gets `EBADF`, the second reconnects and waits forever.
On macOS an old send timing out after an explicit reconnect also cleared the replacement connection.
**Fix:** bind each operation to a connection *generation* captured before lock acquisition; invalidate on
close; abort cleanup may only invalidate its originating socket.

### P1 — aborted stream sends strand concurrent receivers (macOS)
The stream reader uses `loop.sock_recv`, outside `_WAITERS`, so the new timeout/cancellation cleanup
closes its socket without waking it. Reproduced for both timeout and cancellation: the receiver stays
pending holding `_recv_lock`, subsequent sends raise `ConnectionError`, and even after close+reconnect a
new receive stays blocked behind the original. On the parent, cancelling the blocked send let the
concurrent receiver get its reply in 3/3 trials.
**Fix:** track active stream I/O with its connection and terminate it on invalidation; release
`_recv_lock` before reuse; regress cancellation and timeout during simultaneous receive.

### P1 — an incomplete versioned header silently changes replay decisions
`World.model_validate()` fills defaults and ignores unknown fields, so a structurally incomplete header
is accepted. With the 13-event Alex fixture, changing only the header's world:

| Header world | Final state |
|---|---|
| original | `IDLE` |
| `known_names` removed | **`THINKING`** |
| `known_names` misspelled | **`THINKING`** |
| `{}` | **`THINKING`** |

**Fix:** require the complete version-specific world schema, reject unknown or missing fields, and require
explicit initial-world binding when recording.

## P2s
- Replay counts timestamps from malformed rows when reopening (`replay.py:100-116`): a dropped row at
  1,100,000 blocked appending a valid event at 1,010 after 1,000.
- Reopening with the *same* initial world permits two independent sessions to merge: a second session
  reaching `LISTENING` combined into a replay ending `ATTENDING`, zero drops.

## Confirmed closed
B1 (600/600 unique events on both transports), B4 teardown, B5 SEQPACKET requirement + WARNING fallback,
B6 accounting/timestamps, P3 oversize asymmetry, P3 dynamic registries. `SO_PEERCRED` deferral judged
acceptable for M1 under a single-account deployment; writable parents remain a documented risk.
