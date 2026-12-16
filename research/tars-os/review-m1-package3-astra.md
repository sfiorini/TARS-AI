# Round 1 review — M1 package 3 (deploy/doctor/web/core), at `8ef3cc7`

**SIGN-OFF: REJECTED** — nine P1s. Two of them invalidate previously recorded evidence.

## P1s

1. **The PCA9685 probe reads the wrong register.** MODE2 is `0x01`; the probe read `0x06`
   (`LED0_ON_L`). Proven both ways: real `MODE2=0x04`/`LED0=0x00` **failed**; real `MODE2=0x00`/`LED0=0x04`
   **passed**. → The "MODE2 is 0x00" observation in `S2-evidence.md` is **withdrawn**.
2. **`WatchdogSec=10` terminates a working core.** Astra ran a transient user service on the Pi:
   accepted a `Tap`, published `ATTENDING`, then `Finished with result: watchdog`, runtime **10.101 s**.
   Four other units reference modules absent from this commit and would fail earlier.
3. **The RT grants do not reach the user manager.** Login shell: rtprio 95, memlock unlimited.
   Transient user service: rtprio `(0,0)`, memlock `(8388608, 8388608)`; `check_rt_priority()` failed
   `EPERM` there and `mlockall(MCL_CURRENT)` failed `ENOMEM`. The doctor's "RT PASS" was a login-shell
   result, not a service result.
4. **The PipeWire probe cannot parse the robot's real `pw-dump`.** PipeWire 1.4.2 emits a `metadata`
   array (`subject`/`key`/`type`/`value`); the parser searches property dictionaries and accepts
   `default.configured.*`. Live, the defaults and both links were correct and the doctor returned
   `(False, 'pipewire defaults unknown…')`; a configured-only fixture passed.
5. **Failed hardware probes produce an overall healthy exit.** `EACCES`, `EIO` and short reads all
   returned `True`; malformed thermal output passed; `NaN` passed comparison; CLI exit 0.
6. **The doctor checks the wrong secrets store** — `~/.config/tars/secrets.toml` instead of the specified
   `/etc/tars/secrets.toml`; absence counted as success; a *directory* with mode 0600 passed.
7. **Epoch polling permits stale speaker evidence.** 250 ms polling; a follow-up with an epoch-7 match
   was admitted after the source advanced to 8, before the poll. A failing source behaves the same.
8. **Core restart reuses identities.** Two successive instances generated identical
   `(session=s1, turn=1, attempt=1, ack=1, epoch=7)`; the first instance's saved `TranscriptReady`
   produced `THINKING` in the second.
9. **Bus clients can fire core-owned deadlines.** A SEQPACKET client sent a matching `TRANSCRIBE`
   timer and the core returned `IDLE, transcription timed out` with **3997 ms remaining**.

## P2s
Bus-delivered timers bypass deadline ownership; authenticated mode changes update a disconnected
`app.state` while the reducer stays `normal`; default doctor invocation never probes the running bus
(and `S_ISSOCK` is not checked); state publication exposes empty snapshots (52 invalid reads observed
during 200 stale deliveries) and republishes stale drops; shutdown leaks untracked tasks and timer
dispatch; the core retains every effect for its lifetime (27,000 effects / ~14.75 MB after 1,000 cycles);
web auth lacks the required rate limiting and returns 500 on a non-ASCII bearer header.

## P3
Scheduler tests replace reducer-issued deadlines before asserting them, cancel an arm on the wrong turn,
and therefore miss two regressions: omitting both original long-duration arms and removing same-turn
`ARM_EXPIRY` protection both still pass.

---

# Round 2 (delta) — REJECTED

13 commits verified; laptop 379/2-skip, Pi 381, mypy + ruff clean. **Six of nine P1s closed cleanly**
(1a MODE2 correct with an address trace `[0,6]`→`[0,1]`; 1c fail-closed; 1d secrets; 2a watchdog — Pi
observed two real `WATCHDOG=1` datagrams 4.999 s apart; 3c timer ownership — external timeout rejected
with 3,959 ms left).

## Three new P1s

**B1 — pending evidence can authorize a future attempt.** Evidence is queued *before* checking whether its
attempt exists, and evaluated against the world at recovery. Submitted a `GateResult` + `TranscriptReady`
for the *next* turn while in `FOLLOW_UP` with a regressing clock; after onset and gate entry, recovery
drained both and entered `THINKING`. The queue survives turn changes and retained all **5,000** injected
entries; draining uses `pop(0)`.

**B2 — counter reset or rollback recreates accepted identities.**
| Counter | Result |
|---|---|
| intact | old transcript rejected |
| **deleted** | `g1-s1` reused → **`THINKING`** |
| **rolled back to 1** | `g2-s1` reused → **`THINKING`** |
| **`-1`** | generation zero minted → legacy transcript accepted |
| nonnumeric | startup refused |
Also: `fsync`+rename lacks parent-directory sync.

**B3 — existing v1 recordings no longer replay.** `boot_generation` was added to `World` while the header
schema stayed at version 1 and required keys are derived from the *current* model. A real recording made at
`8ef3cc7` replays in its own reader (`LISTENING`) and fails in the new one:
`ReplayHeaderError: invalid replay header world: missing fields ['boot_generation']`.

## Partials
- **1b** — the `pactl`-only path still reports verified USB links without graph evidence; removing both
  endpoint nodes or setting both links to `error` still PASSed.
- **2b** — the Pi still has `LimitRTPRIO=0` and no installed drop-in; the memlock check inspects the limit
  rather than attempting `mlockall` as §14.1 requires.
- **3b** — with an intact counter, previous-boot `VadSilence` and `TtsFirstFrame` still advanced the new core
  to `GATING` and `SPEAKING`.
- **P2** — `web.py` still builds an unwired app; calling `core.apply_mode` directly raises HTTP 500 at
  `core.py:296` because the synchronous endpoint runs in a worker thread.

## Rulings given
Deleting the four placeholder units — **accepted** (no dangling dependencies; restore each with its module).
Legacy generation zero — **accepted in principle**, but B2/B3 defeat it. Thermal separation — **accepted**;
doctor success must never be read as S4 clearance. Scheduler P3 — **deferred**, no runtime regression.

---

# Round 3 (delta) — REJECTED

B2 **closed** (five starts with counters 1,2,1,2,1 → five distinct identities; all seven event types
fenced). B3 **closed** (genuine fixture: `LISTENING` at `8ef3cc7`, failed at `8f49620`, `LISTENING` at
HEAD). 1b **closed**.

## My RT verification was wrong — second time on the same claim
I checked with `systemd-run --user --scope`, which **inherits the caller's environment** (the login shell).
A transient **service**, spawned by the user manager, is the correct probe:

| context | RTPRIO | MEMLOCK |
|---|---:|---|
| login shell | 95 | unlimited |
| **transient scope (what I measured)** | 95 | unlimited |
| running user manager, PID 1172 | **0** | **8 MiB** |
| **transient service, parent 1172** | **0** | **8 MiB** |

And `daemon-reload` updates unit configuration but **not the running manager's hard limits** — restarting
the user manager is required. So the grant is **not** in effect, my "it's live" claim is withdrawn, and the
correct step is `loginctl terminate-user` / reboot followed by re-verification in service context.

Also: use `MCL_CURRENT` alone for the `mlockall` probe, not `MCL_FUTURE` (design §3.4 agrees; `MCL_FUTURE`
exposes later allocation and stack growth to failure for no benefit).

## Three new P1s, all from `151e3d8` (the pending-evidence queue)
1. **Overflow fails open.** With a pending yes/no question and transcript `yes`: 15 anchor clears +
   a legitimate current-attempt **confident mismatch** ⇒ `IDLE`; **16 clears + mismatch ⇒ `THINKING`**.
   A refused *transcript* fails closed, but a refused *mismatch* degrades to `UNKNOWN`, which lets rule (c)
   admit the speaker. Reserving capacity per channel cannot guarantee this; increasing 16 cannot either.
2. **Pruning discards valid session-scoped revocations.** A queued `AnchorCleared(version=2)` during
   `FOLLOW_UP` was pruned on turn advance despite unchanged session and epoch; a later version-1 match then
   admitted. Also reproduces with the default `turn_id=0`.
3. **Duplicate suppression conflates epochs.** An epoch-7 match and an epoch-8 confident mismatch for one
   attempt: the second was rejected as a duplicate, recovery at epoch 8 invalidated the first, and the
   pending answer entered `THINKING` at 1,200 ms.

## Decision: delete the queue, fail closed instead
Three consecutive rounds have found admission-safety defects inside the pending-evidence queue, and each
fix moved the hole rather than closing it. The requirement was only "epoch freshness gates admission".
Queuing was an implementation choice, not a requirement. **Drop the queue entirely:** evidence arriving
without an established fresh clock fails the attempt closed (`IDLE` + a surfaced error) — nothing retained,
nothing pruned, nothing deduplicated, so none of the three defects can exist. A robot that stops listening
when it cannot trust its clock is correct; one that guesses is not.

---

# Round 4 (delta) — REJECTED on one P1

Queue deletion closed all three round-3 P1s; `EvidenceUnavailable` closed across all six states with zero
restarts and a genuine `AudioStall` still restarting; `MCL_CURRENT` verified (`mlockall(3)` → `mlockall(1)`);
v1 key count 44 confirmed against the original model, the recorded fixture and the migration schema.

## P1 — stale evidence can abort an unrelated current turn
`core.py:273-276` checks **freshness before ownership**; `:342-344` then attributes the failure to the
*current* turn. One failed clock read, through the real Pi bus:

| late event | before | at `e44d3b5` |
|---|---|---|
| cancelled transcript after a replacement tap | `ATTENDING` → ack → `LISTENING` | **`IDLE`**, ack ignored |
| attempt-1 gate result after speech resumed | `LISTENING` → `GATING` | **`IDLE`**, silence ignored |

That reintroduces the cancelled-transcription defect and violates C2/C5. **Fix:** reject independently
identifiable stale evidence **before** synthesising the failure; keep session-scoped clears and
potentially-newer epochs. Keep the queue deleted.

## P2 — external clients can manufacture a clock failure
A Pi client using the published turn/boot identities drove `GATING → IDLE` with its own error text over the
`0600` socket, while an equivalent `TurnFailed` was ignored. `EvidenceUnavailable` is core-owned and has
broader authority than `TurnFailed` — drop it at bus ingress alongside `TimerFired`.

## Rulings
- Bus ingress exposure: **fix now.**
- `FOLLOW_UP` teardown on clock loss: **correct** — abnormal termination, not normal closure.
- Transient clock failure aborting: **accepted** — an isolated failed watcher poll leaves the conversation
  alive; the P1 concerned evidence already known to be irrelevant.

---

# Round 5 (delta) — REJECTED on two P1s, both epoch-scoping in the prefilter

P2 (bus-forged `EvidenceUnavailable`) **closed** — a Pi forgery left `GATING` unchanged with zero
`SurfaceError` effects, while trusted dispatch still aborted.

## B1 — duplicate suppression discards a newer-epoch confident mismatch
`core.py:108-110` consults `gate_result_received` **before** synchronisation, even when the incoming epoch
is newer — but epoch advancement explicitly resets that flag (`reducer.py:393`). Pi SEQPACKET: accept epoch-7
`MATCH` → advance source to 8 between polls → deliver epoch-8 confident `MISMATCH` then transcript `yes`.
The mismatch caused **zero clock reads**, the transcript synchronised, erased the match, and rule (c)
admitted at the gate deadline → `StartThinking`. Both `e44d3b5` and an intervening-poll control reached `IDLE`.

## B2 — anchor-clear ordering crosses epoch boundaries
`core.py:84-87` compares clear versions across epochs, contradicting C5. Pi SEQPACKET: epoch-7 clear v2 →
follow-up turn → source advances to 8 → epoch-8 old-turn clear v2 causes **zero clock reads** → epoch-8
v2 `MATCH` synchronises, resets the watermark, authorises `THINKING`. Version 1 reproduces identically.

## Also: applicability overlooked in one more case
A duplicate `AnchorSet(v1)` after a replacement tap still aborts `ATTENDING` on a regressing clock — the
filter checks turn age only (`core.py:93`) and misses the reducer's obsolete-enrolment guard
(`reducer.py:286-292`).

Both B1 and B2 also **silently dropped applicable evidence when the source regressed**, bypassing
`EvidenceUnavailable` — a silent drop where a loud failure was required.

## Fix
Scope gate-result duplicate suppression and anchor-clear version comparison to **`ev.epoch == w.epoch`**;
a newer epoch must reach synchronisation. Align the `AnchorSet` obsolete-enrolment guard with the reducer.
Route applicable-but-unverifiable evidence to `EvidenceUnavailable` rather than dropping it.

## Rulings given (both confirmed)
Directional staleness confirmed **with epoch scoping**; skipping opportunistic sync confirmed for
*provably* stale evidence — "B1 and B2 demonstrate why the classification must be correct first".

---

# Round 6 (delta) — all four closed; two new defects; one structural recommendation

B1, B2, B3, B4 all **closed** and verified on the Pi (B1: zero clock reads + `THINKING` at `7056e71` →
one read + `IDLE` at `801187d`; B2: `MATCH→THINKING` → `UNKNOWN→IDLE` for v1 and v2; B3 preserved
`ATTENDING→LISTENING`; B4: **zero** silent drops among **3,741** applicable cases, against 844 before).

## New P1 — an already-closed speaker channel aborts a valid turn
Epoch advancement resets `gate_result_received` but **preserves `gate_evidence_closed` and the absolute
deadline**, so a newer-epoch result arriving *after gate closure* is provably inapplicable even post-sync.
Pi SEQPACKET, original 1,200 ms timer, timely epoch-7 match, then an epoch-8 result while the source read 5,
then recovery + valid transcript:

| revision | clock reads | after late result | after transcript |
|---|---:|---|---|
| `7056e71` | 0 | GATING | THINKING |
| `801187d`→HEAD | 1 | **IDLE + SurfaceError** | IDLE |

Reproduced on wake and follow-up turns, and at exactly 1,200 ms before the timer fired.
**Fix:** apply the reducer's F3 closure and absolute-deadline checks to current-attempt gate results
*before* synthesising a freshness failure; keep the newer-epoch path while the channel is still open.

## New P2 — a negative clear version aborts an unrelated acknowledgement
`AnchorCleared(version=-1, epoch=8)` passes wire validation but cannot apply after synchronisation (the
reset watermark is zero), so it should be **stale**, not a freshness failure. Since `91ac4b9` it produces
`IDLE` with a freshness error during replacement `ATTENDING`.
**Fix:** reject negative clear versions independently of epoch; preserve zero (the reducer accepts it after
advancement).

## Structural recommendation (the durable fix)
> "Extract a shared pure applicability predicate when correcting the deadline regression to prevent further
> drift."

The prefilter now re-implements the reducer's applicability rules in a second place. Every round has moved
the hole because the two definitions drift. One pure predicate, used by both, ends the class.

## Judgement calls
B3 widening **accepted** (capture ownership and positive enrolment versions survive epoch advancement). B2
transcript `"launch codes"` **accepted** as isolating rule (a). Unscoped transcript duplication **accepted**
(`transcript_received` is preserved across epoch advancement; Pi duplicate caused zero clock reads).

---

# Round 7 — **SIGN-OFF: APPROVED**, CONVERGED

D1, D2, D3 closed and independently verified on the Pi. Zero behavioural differences across **86,760**
reducer comparisons using 68 reachable snapshots. Laptop 517 / 2 skipped, Pi 519, mypy clean (12 files),
ruff clean.

## The guard-drift test is real (this was the point of the exercise)
Adding a reducer-only rejection of zero clear versions failed **2** agreement rows; removing the closure
clause failed **4**; removing the enrolment guard failed the ahead-turn row. So the 53-row matrix genuinely
fails if the predicate and the reducer disagree — one source of truth, with a test that keeps it one.

Clock divergence checked: both calls use the same event-loop clock, sampled separately; forcing time across
a deadline boundary during a successful sync correctly dropped the result.

## Judgement calls
1. **Accepted with qualification** — exact reducer identity checks are necessary; the *enrolment remnant*
   at `reducer.py:304` is optional (replacing it with exact turn equality preserved all 290 targeted tests
   and every differential comparison). Deferred as nonblocking.
2. Late transcripts must reach F2 — **accepted** (verified timeout at the deadline, acceptance 1 ms before).
3. Both synthetic unreachable-shape differences — **accepted**.

## M1 complete
Three packages, signed off:
- **P1** domain/gate/reducer — 9 review rounds
- **P2** bus/replay — 5 rounds
- **P3** deploy/doctor/web/core — 7 rounds
Final: **517 passed / 2 skipped (laptop) · 519 passed (Pi)**, mypy strict clean (12 files), ruff clean.
