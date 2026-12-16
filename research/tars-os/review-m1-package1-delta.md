# Astra delta review — M1 package 1 fix pass

**Sign-off: no.** 10 of 15 round-1 findings fully closed. Five partial, with **8 new defects**
(4 × P1, 4 × P2) introduced by the fixes. All reproduced.

Astra independently verified all 37 fix-pass tests pass, and replayed them against `8e61725` confirming
34 failures / 3 existing passes.

## Closed cleanly
F1 (barge-in cancellation) · F3 (late speaker evidence) · F4 (absolute EOT cap — *no deadlock
reproduced in 384 sequences*) · F5 (expired follow-up) · F7 (exact turn/attempt identity) ·
F10 (vocative veto reachable; config changes cannot leak in) · F11 (arm expiry) · F12 (idempotent
evidence) · F14 (session closure) · F15 (single writer; frozen snapshots on every return path).

## New P1 defects

**B1 — a cancelled transcription can abort a replacement acknowledgement.** A tap during `GATING`
cancels transcription but retains the old turn/attempt/deadline. An abandoned `TranscriptReady`
arriving later hits the timeout branch before the state check, emitting `SurfaceError`, teardown and
`CloseSession` → `IDLE`, while the replacement `AudioReady` is ignored.
*Fix:* reject transcription completions outside `GATING` **before** deadline processing; clear
deadlines when entering `ATTENDING`; test both sides of the old deadline.

**B2 — clearing an anchor does not invalidate an already-recorded match.** The version comparison
happens when `GateResult` arrives, so a later clear cannot revoke it, and `>=` lets equal-version
evidence resurrect a cleared anchor.
| Order before transcript `"yes"` | Result |
|---|---|
| clear v6 → MATCH v5 | `IDLE` |
| **MATCH v5 → clear v6** | **`THINKING`** |
| clear v6 → MATCH v6 (active or inactive) | **`THINKING`** |
*Fix:* bind the cached verdict to the anchor version it was evaluated against; invalidate on any
anchor change; explicit clears take precedence over same-version evidence.

**B3 — routine endings now request an audio restart.** Every ordinary follow-up expiry, silent gate
rejection and tap interruption emits `RestartAudio`. The design reserves restart for stall/abort;
audio owns mic, playback, AEC, models and the sample clock.
*Fix:* separate normal closure, interrupted-work cancellation and audio recovery; assert **absence** of
`RestartAudio` on healthy completion.

**B4 — pending-question admission accepts non-answers and permits extended deadlines.** Token-subset
matching admitted `"or"` and `"or or"` for `"tea or coffee?"`, rejected `"yes"` for
`"would you like tea?"`, and a producer-supplied deadline of 9500 ms bypassed the 2.5 s design limit.
*Fix:* typed permitted answers (including yes/no), enforce the maximum window in the reducer, negative
tests for connective-only answers and excessive deadlines.

## New P2 defects

**B5** `ever_enrolled` is lifetime-monotonic and now crosses session boundaries, so rule (b) becomes
unavailable forever after the first enrolment. **Rejected as an implicit policy change** — resolve the
session boundary explicitly.
**B6** `AudioReady(turn_id=888, ack_id=current)` started capture on turn 1: readiness validates
`ack_id` but not `turn_id`.
**B7** Task 10's timer sketch cannot execute the corrected contract — it handles only `CancelTimers` and
reconstructs `TimerFired` from turn+name, so `GATE` and `TRANSCRIBE` are dropped and the FSM stays in
`GATING`. Plan must be corrected before that task is implemented.
**B8** Several regression tests overstate their coverage: the F2/F5 boundary tests do not replay the
same two original events in both orders; F11 injects an unidentified expiry *after* the valid expiry
already cleared the window; and the file header's "every test failed" claim is false (F3/F11/F14
already passed). Production behaviour verified correct — the tests are simply weaker than described.

## Adjudication of the implementer's eight judgement calls
1 `TurnFailed` rejected in `GATING` — **accept**; attempt-scoped `TranscriptionFailed` covers it and an
attempt-scoped crash reached `IDLE` with an error.
2 Per-name cancellation — **accept**, pending B7.
3 Lifetime-monotonic `ever_enrolled` — **reject**, B5.
4 Restart on silent rejection — **reject**, B3.
5 Refused resumption stays in `GATING` — **accept**; 384 sequences, zero stuck.
6 Equal-version anchor evidence applies — **reject**, B2.
7 Token-subset answer matching — **reject**, B4.
8 Private mutable Pydantic subclass — **accept**; the private builder never escaped.

## Round 4 (delta, at `32520ec`)

**B2a closed · B2b closed · B4b closed · B4a partial.** 13 failures reproduced on the parent commit,
36 targeted passes after. Two new defects (1 × P1, 1 × P2).

**On the disagreement: implementer right, reviewer wrong.** Design §4.3 makes rule (c) independent of
anchor availability, so a standalone clear invalidates speaker evidence while preserving the pending
question; both disputed orders correctly reach `THINKING`. The earlier "expected `IDLE`" was incorrect,
and the new tests encode the right outcome for the right reason.

### N1 (P1) — discarding obsolete mismatches exposes order-dependent rule (b) admission
`ever_enrolled` is recorded **only when anchor evidence is currently applicable** (`reducer.py:431-435`).
From a fresh `World` with delayed explicit-turn enrolment and a follow-up supplying the first active
anchor, no pending question, transcript `"pass the salt"`:

| Events before transcript | `ever_enrolled` | parent | `32520ec` |
|---|---|---|---|
| Clear v2 → confident MISMATCH v1 | False | IDLE | **THINKING** |
| Confident MISMATCH v1 → clear v2 | True | IDLE | IDLE |

Both final verdicts are correctly `UNKNOWN`, but only one ordering enables rule (b).
**Required:** separate *historical enrolment* from *current verdict applicability*; keep clear
precedence; add both-order regressions with initially-false `ever_enrolled` and a two-token transcript.

### N2 (P2) — explicit yes/no alternatives bypass complete-phrase matching
Adding the independently legal `permitted_answers=("yes","no")` next to `allows_yes_no=True` turns the
correct rejection of `"the no"` into `THINKING`: explicit alternatives fall through to filler-stripped
matching at `gate.py:146-149`. **Required:** apply the complete-phrase requirement to explicit yes/no
alternatives too.

### Risks checked and cleared
Omitted `anchor_version` (defaults to 0, cannot create an unbound verdict); phrase coverage
(`"yes of course"`/`"no way"` fail closed, acceptable for MVP); replay history (bounded — 500 cycles
retained at most one key per single-question turn).

## Round 6 (sign-off, at `cbaff77`) — REJECTED

**N1, version-reuse-after-restart, and the omitted-version P2 are all closed.** All eight C5 tests pass.
Three new findings, all consequences of C5 itself (1 × P1 ×2, 1 × P2).

### M1 (P1) — `AudioStall` invents an unconfirmed epoch
`reducer.py:293-297` increments the epoch **before** a restart succeeds. With publisher epoch 7 and
reducer epoch 8: `AudioReady(epoch=7)` is dropped; genuine enrolment and a confident mismatch at epoch 7
are dropped, so rule (b) admits `"pass the salt"`. Duplicate stall notifications push the reducer to 9,
making a genuine restart to 8 insufficient.
**Fix:** abort and request recovery on stall; advance epoch **only** on authoritative publisher
confirmation (`AudioEpochChanged`), never locally.

### M2 (P1) — current-provenance `AnchorSet` still loses enrolment history to version ordering
`reducer.py:263-268` discards an obsolete `AnchorSet` **before** recording historical enrolment. Same
session, same epoch, same explicit turn, then an inactive v2 gate result and `"pass the salt"`:

| Order | `ever_enrolled` | Decision |
|---|---|---|
| Set v1 → clear v2 | True | IDLE |
| Clear v2 → set v1 | False | **THINKING** |

**Fix:** record verified historical enrolment independently of whether the anchor can become active. A
provenance-valid `AnchorSet` means enrolment *happened* — that is history, not applicability.

### M3 (P2) — epoch invalidation retains the previous gate completion
`reducer.py:341-347` clears the cached verdict but keeps `gate_result_received`, which gates admission at
`reducer.py:752`. With a pending question expiring at 5100 ms, transcript `"yes"` at 4600 ms and gate
deadline 5550 ms: old `UNKNOWN` → epoch change gives **THINKING**, while epoch change → same result gives
**IDLE**. **Fix:** invalidate `gate_result_received` with the rest of the speaker evidence on epoch change.

## Round 7 (sign-off, at `b565e58`) — reviewed by GLM-5.4 (D13, Astra quota exhausted)

**M1, M2, M3 all closed correctly.** It reproduced 142 tests at HEAD, verified the pre-fix claim
against `cbaff77` and *corrected it*: the new file holds **8** tests, not 7, and **6 failed / 2 passed**
pre-fix (the 7th passing one being a "still drops" negative guard that should pass on both sides).
Substance holds — every behavioural regression test failed before its fix.

It also confirmed the three pre-existing test edits are legitimate consequences rather than weakenings.

### B1 (P1, new in this commit) — the `AudioStall` turn-id guard silently discards a first genuine stall
`reducer.py:216` drops any `AudioStall` whose non-zero `turn_id` differs from the current one,
**regardless of `audio_stall_pending`**. That clause did not exist at `cbaff77` and is outside M1's stated
scope ("duplicates dropped while pending and IDLE").

Contradicts the design (§4.2 handles `AUDIO_STALL` from any state with guard `—`), the plan sketch
(handles it unconditionally), F7 (`AudioStall` is not turn-scoped), and there is no producer contract
saying a stall carries the reducer-current turn.

Reproduced: turn 1 `LISTENING` → `NO_SPEECH` aborts to turn 2 `IDLE` → `AudioStall(turn_id=1)` ⇒
**`[]`, no `RestartAudio`**. Same when turn 3 is already `LISTENING`. Parent yields `RestartAudio`.

A stall is a **global audio-health signal** and a hung process cannot report itself, so detection
routinely lags a timer-driven abort — this is the common ordering, not an exotic race. The robot stays
deaf until something outside the reducer restarts audio.

**Fix:** dedup keyed on `audio_stall_pending` — honour any stall when no recovery is in flight; keep the
benefit of ignoring a retransmission *after* confirmed recovery.

**Non-blocking note:** `AudioNotReady` does not clear `audio_stall_pending`, so
`stall → tap → AudioNotReady → IDLE` swallows a later stall. Defence-in-depth only, since the §3.3
producer contract bumps the epoch on every real restart — but worth clearing.

**SIGN-OFF: REJECTED** on B1 alone.

## Round 8 (delta, at `f4c7551`) — reviewed by GLM-5.4 — **SIGN-OFF: APPROVED**

B1 and the `AudioNotReady` clearing both **closed**. Differential evidence across **130,114 stall probes
from 18,717 sampled states**: the fix accepted **51,176** stalls the parent dropped (all genuine B1
cases) and dropped **none** the parent accepted.

The `last_stalled_turn_id` concern **reproduces but is not a defect of the fix**, for three reasons:
accepting a stall calls `_abort` which increments `turn_id`, so the FSM is never still on the stalling
turn; the parent dropped the same event under its blanket rule, so the fix's drops are a strict subset;
and the dropped event is byte-identical to a genuine retransmission, because `AudioStall` carries nothing
but `turn_id` (the better end state needs a producer-supplied identity that does not exist yet).

### Two P3 findings — one is a weak test, and the owner's rule is to fix broken tests
1. **`AudioStall.turn_id` producer contract is implicit** (`domain.py:337`) — the rule is correct only if
   a genuine stall carries `0` or the FSM's current turn. Document it in the docstring.
2. **Tests do not pin the watermark source** — changing `reducer.py:312` to record `ev.turn_id` instead of
   `w_in.turn_id` **still gives 146 passed**: the mutant survives. Removing the rule, removing the
   `AudioNotReady` clearing, and changing `<=` to `<` are each caught. Add the missing assertion.

### Deferred (pre-existing, same shape, not blocking)
ATTENDING-timeout abort does not clear `audio_stall_pending`; after stall → tap → 1.5 s timeout a later
stall in IDLE is still dropped as in-flight. Cheap to fix and the same "robot stays deaf" consequence.
