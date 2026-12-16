# Astra review — M1 package 1

**Verdict: Fix first.** Independently reproduced 25 passing tests, clean `mypy --strict`, clean Ruff at
`8e61725`. Across 720 adversarial event permutations, empty/whitespace transcripts and previous-turn
transcripts never unlocked thinking; tagged stale attempts dropped without effects; speech onset
protected against no-speech timeout; stale/expired wakes dropped.

**Cancellation, deadline, identity and admission defects preclude sign-off.**

## P1 (all verified by reproduction)

1. **Barge-in leaves the previous turn running.** `_enter_listening` cancels timers only — no
   `CancelLLM`, `CancelTools`, `CancelTTS`, `FlushStream`. Observed effects: `CancelTimers@1,
   StartCapture@2, ArmTimer×2, PublishState@2`. The interruption protocol is defeated.
2. **C1 accepts transcripts after their deadline.** `_enter_gating` never records the absolute
   transcription expiry; a late `TranscriptReady` at 9900 ms (due 5100) still emitted `StartThinking`.
   Reversing result/timeout order at 5101 ms gave `THINKING` vs `IDLE`.
3. **Gate accepts speaker evidence after its deadline fired.** `gate_deadline_fired` allows evaluation
   but leaves the channel open: `MATCH` at 7350 ms after a 7200 ms deadline authorised a follow-up.
4. **C3's absolute EOT cap can be extended indefinitely.** `capture_started_ms or now` treats **0 as
   missing**; `max(1, remaining)` reopens an expired capture. Three resumptions scheduled 18300 /
   22300 / 27300 ms instead of 15000; one run reached attempt 62 at 30200 ms. The existing test checks
   the stored field and injects the cap manually — it never checks the emitted deadline.
5. **Expired follow-up windows still admit speech.** `_follow_up` ignores `window_deadline_ms`;
   `SpeechStart` at 8001 ms with expiry at 8000 ms emitted `StartCapture`.
6. **A replaced acknowledgement can complete or abort its successor.** `ATTENDING` has no generation
   id; `AudioReady`/`AudioNotReady` have no identity check. `Tap@0 → Tap@1499 → old timeout@1500`
   aborted the second tap; `AudioReady(turn_id=888)` started capture while the turn was 1.
7. **Default turn IDs bypass stale protection.** `turn_id=0` is a wildcard for six turn-scoped event
   types: `TtsFirstFrame()` entered `SPEAKING` on turn 2 while `TtsFirstFrame(turn_id=1)` correctly
   dropped. `TurnFailed` carries no attempt identity and aborted attempt 3.
8. **Stalls and abandoned captures lack teardown.** `AudioStall` goes through generic `_abort` (no
   worker cancels, no flush, no audio restart). The only `StopCapture` in the reducer is the
   no-speech timeout; a tap interrupting an active capture emits none.
9. **Stale anchor evidence can authorise a different speaker.** `AnchorSet`/`AnchorCleared` bypass the
   turn guard and versions move backwards (turn-1 `version=1` overwrote `version=9`); a `MATCH` carrying
   `anchor_version=5` after `AnchorCleared(version=6)` restored the old anchor and admitted `"yes"`.
10. **The vocative veto is unreachable through the reducer.** `accept_followup` is only called with an
    empty name set, so `"hey alex pass the salt"` entered `THINKING`. *(Astra overturned my deferral:
    M1 requires the pure vocative scenario and it needs no hardware.)*

## P2

11. **`ARM_EXPIRY` is cancelled during normal operation** — same turn as the ack, so a valid wake and
    `AudioReady` both emit turn-wide cancellation. Clock guard still rejects expired wakes, but
    `armed_until_ms` never clears.
12. **Final evidence remains overwriteable** — a second `TranscriptReady` replaced a finalised one; a
    late failure aborted it; duplicates emit `PublishState` with an unchanged world.
13. **Pending-question admission is unreachable and overly permissive** — nothing sets it; manually
    seeded, `"stop"` was admitted as an answer; omitting the clock disables expiry.
14. **`CloseSession` targets the new turn and retains the closed session id** — closing turn 1 emits
    `CloseSession(turn_id=2)`, and `session_id` survives into the next tap.
15. **Single-writer depends on caller restraint** — models are mutable; stale-drop branches return the
    *same* world object by reference, so a caller can mutate returned state.

## Adjudication of the eight disputes

1. Implementer correct (raw tokens). 2. Implementer correct on placement, **incomplete on semantics**
(needs the clock and real answer matching). 3. Implementer correct. 4. Implementer correct, though
`CloseSession` retains the identity defect. 5. Implementer correct. 6. **My decision correct** — C2
requires both increments; resumption is redundant but harmless. 7. Implementer correct to flag it;
**my deferral was wrong.** 8. **My decision correct**; apply the same strictness to expiry.
