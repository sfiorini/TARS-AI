# Astra delta round 3 — package 2, at `86e0182`

**SIGN-OFF: REJECTED** — two verified session-boundary defects, one with **zero reported drops**.

## Closed cleanly
P1-a (connection generations), P1-b (stranded stream receivers), P1-c (strict header worlds), P2-1
(watermark per session). Verified independently: per platform, 124/124 burst messages arrived, 120 stop
races and 20 mid-shutdown probes completed, 300 peers observed closure, 200 stale operations failed and
50/50 replacement sends arrived. Accept loop correct; no residual waiters.

## New P1s — both inside the session-boundary implementation
1. **An unterminated final row swallows the new session boundary.** The writer strips line terminators
   while inspecting, then appends a boundary without a preceding newline. A truncated final event with no
   trailing newline ⇒ **1 session recovered instead of 2**, replay ends `THINKING`, drops still reported
   as 1 — so the damage looks like a normal drop.
2. **A previous Recorder can write into its replacement's session.** Open A (Alex) → open+close B (`World()`)
   → record 13 Alex events through **A**: session 0 is empty, session 1 holds all 13 and ends `THINKING`
   with **zero drops**. The parent commit rejected B's conflicting world outright.

## New P2
3. **A damaged boundary discriminator bypasses strict validation.** `kind` deleted or misspelled while
   retaining the full session record ⇒ one merged session, `THINKING`, 13 replayed, 1 dropped.

## Adjudication recorded
- Accept loop (implementer's out-of-scope fix) **accepted** — it was the real hang mechanism and is correct
  under burst, stop races and mid-shutdown connects.
- Requiring an explicit `World` **accepted**; no production callers, clear `TypeError`, v1 files still replay.
- Rejecting unknown fields **accepted** for a deterministic diagnostic; future extensions need a schema
  version and migration.

## Decision: simplify instead of patching a third time
Three consecutive reviews have now found defects *inside* the session-boundary design and nowhere else.
The requirement it was built for — "reopening must not merge two sessions" — is satisfied more simply by
**one file per session**: the boundary concept, its discriminator, its ownership rules and its merge
semantics all disappear, and with them all three defects. A robot should write a new timestamped file per
session anyway, which is also better for support and for shipping a single file to a reviewer.

---

## Round 4 (delta, at `eda4c3b`) — REJECTED on one P1

**Closed:** unterminated-row boundary loss (yes), damaged discriminator (yes — all 28 probes raised),
previous-recorder sequential cross-write (yes).

**Both interpretations ruled correct:** a complete JSON final line without a newline replays normally
(13 events, 0 drops); every `kind`-bearing trailing record fails closed, since `{"kind":"event"}` is
outside the v1 writer format.

**Crash-retry behaviour ruled correct:** zero-byte file accepted; header-only file refused and unchanged;
newline-only file refused and left intact.

### P1 — exclusive creation permits silent header replacement
`"x"` mode exposes a zero-byte file before the header is written. The reviewer paused recorder A just
before its header write; recorder B accepted the empty file in append mode, wrote an **Alex** header and
13 events, then A resumed and overwrote B's header from offset zero with an equal-length **John** header.

| | before A resumed | after A resumed |
|---|---|---|
| known name | Alex | **John** |
| final state | `IDLE` | **`THINKING`** |
| replayed / dropped | 13 / 0 | 13 / **0** |

Same-world variant reproduced P2-2 exactly: two independent sessions (`ATTENDING`, `LISTENING`) merged
into five events ending `ATTENDING`, zero drops. Pre-created empty files also allow duplicate headers.

**Fix:** take an exclusive `flock` on the descriptor **before** checking its size, hold it through header
publication, and refuse competing or non-empty files. Deterministic regressions for fresh and
pre-created empty paths, with the pause point exercised explicitly.

---

## Round 5 — **SIGN-OFF: APPROVED** (at `8ef3cc7`)

The flock P1 is **closed**: lock acquired before the size check and held through header publication;
all three regressions failed on `9b82288`; all 31 replay tests pass on macOS and the Pi.

Independent probes confirmed: context-manager exceptions and `SIGKILL` release the lock; 4,000 refusals
per platform with no descriptor leaks or premature unlocks; crash-retry semantics preserved.

### [P3] deferred — file permission regression
`O_RDWR` imposes an unnecessary **read** requirement. A write-only empty file (`0200`) that was previously
accepted now raises `PermissionError`; a read-only existing recording (`0444`) previously raised
`FileExistsError` and now raises `PermissionError`. Reproduced on both platforms.
Fix when replay is next touched: use `O_WRONLY|O_CREAT|O_APPEND`, and preserve the non-empty refusal
classification on permission failure. **Non-blocking; not a blocker for the MVP path.**

### Accepted as known limitations (advisory locking)
- An external writer that ignores `flock` can still truncate a session file. Advisory locks protect
  cooperating `Recorder`s only; this is inherent to the mechanism, not a defect.
- Replaying a file while it is still being recorded returns the flushed prefix with zero drops. Valid for
  live diagnostics; it does not establish session completeness. Documented rather than prevented.

## Package 2 final state
5 review rounds · 6 commits · **341 passed / 2 skipped (laptop) · 343 passed (Pi)** · net −70 lines in
`replay.py` after the boundary machinery was deleted.
