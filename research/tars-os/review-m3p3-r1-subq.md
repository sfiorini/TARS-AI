# M3 P3 — round 1 review, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `14d2d25..d60b126`. **SIGN-OFF: REJECTED** — 1 P1 + 3 P2 + 7 P3 (all verified).
- **[P1] Reminder speech reuses a completed turn id and is silently rejected by tts** (= Hydrogen P0).
  In IDLE world.turn_id is the last completed turn; `_finish_reply` fences (turn_id, generation);
  reminder mints a new generation at same turn_id → clause + end dropped; `TtsControlClient.synthesize`
  returns nothing and `handle_command` ignores False; reminder already marked fired → lost; in-flight
  marker blocks 120 s. Verified on real player: synthesize(7,3) then synthesize(7,4) → only first
  spoken. Fix: identity accepted by player (lexicographic (turn_id, generation) or dedicated monotonic
  reminder sequence) + core test with real TtsReplyPlayer.
- **[P2] `_JOB_AM_RE` "I am now <X>" consolidates to single-valued job** — "I am now tired" supersedes
  job teacher. Drop from consolidation or require article+job shape.
- **[P2] reminder marked fired after turn started then dropped by IDLE gate** (poller race — same as
  H P1): re-check after claim; roll back to pending or queue.
- **[P2] in-flight reminder marker cleared only by matching TtsDone/TurnFailed** — ack/cancel/send
  failure leave it 120 s. Clear on any fence/cancel or tts terminal event.
- **[P3] chunk budget excludes the commit transaction** (add_episode/mark after elapsed measured;
  mark is one UPDATE per turn, uncapped).
- **[P3] episode committed before turns marked → failures duplicate episodes**; persistently failing
  turn re-fetched every run and writes an episode each time. Mark+insert one txn or skip empty chunk /
  record failed turn retry.
- **[P3] `</memory>` delimiter not escaped** against stored text.
- **[P3] LLM proposals not grounded in base turn text** (injection can create fresh proposal; model's
  cardinality trusted not clamped).
- **[P3] rule-parser edges:** "remind me in 5 minutes to" → text "to"; 5000-digit int() ValueError
  propagates (no unparseable note); "in five minutes remind me to stretch" silently ignored;
  "remember to buy milk" → note fact "to buy milk" no confirmation/reminder.
- **[P3] consolidation idle clock from turn start** — long turn consolidated mid-flight (state not
  checked); split turn across episodes. Gate State.IDLE + refresh activity at turn end/bus.
- **[P3] stray empty memory DB** on default state path; suite with TARS_STATE_DIR tmp leaves probe
  dir empty; delete stray file (but note Hydrogen found test_core_logging.py main() tests DO open it —
  fix those too).
