# M3 P3 — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope `14d2d25..d60b126`. **SIGN-OFF: REJECTED** — 1 P0, 5 P1, 2 P2, 1 P3 (all verified).

## P0
- **[P0] `TtsReplyPlayer` turn-id fence drops every 2nd+ idle reminder; Tap → 120 s lockout / overlay.**
  ReminderFired/TtsDone in IDLE leave turn_id unchanged (T). Reminder 1 speaks (turn_id=T, gen 1) →
  `_fence_locked(T,1)`. Reminder 2 marks fired in SQLite, sends synthesize/end (T, gen 2); submit requires
  `generation > fence_gen and turn_id > fence_turn` → both dropped silently; reminder lost in SQLite,
  no TtsDone/TurnFailed, 120 s lockout. On Tap/WakeDetected `_enter_attending` emits PlayAck(T) without
  CancelTTS: cancelling a live reminder suppresses TtsDone → 120 s lockout; Tap before `_speak_reminder`
  sends synthesize isn't stopped (no IDLE re-check; play_ack doesn't advance fence when _active None) →
  reminder plays over ATTENDING/LISTENING. FakeTts/_FakeTts omit the fence → masked in tests. Verified
  direct TtsReplyPlayer run (`submit_synthesize(0,2,…)` returned False). Fix: dedicated tts_channel
  reminder command/flag fenced by (generation, boot_generation) independent of _fence_turn, cancellable
  on PlayAck/CancelTTS/leaving IDLE; re-check IDLE before synthesize; clear `_reminder_turn_id` and cancel
  active reminder on leaving IDLE; CoreLoop+TtsReplyPlayer test with consecutive idle reminders.

## P1
- **[P1] `_poll_reminders_once` IDLE check before `due_reminders()` (timedatectl subprocess up to 2 s)** →
  turn starts mid-poll → marks fired then SpeakReminder dropped (state not IDLE) → lost. Re-check IDLE
  after due_reminders and before mark_reminder_fired; defer/restore pending.
- **[P1] `consolidation_due(last_run=None)` triggers immediately on every boot** (overrides idle_s and
  03:00; `_last_consolidation_s=None`; no state check) → runs mid-conversation after first turn. Reproduced
  midday. Seed last_run or gate schedule on backlog predating slot; update last_activity across turns;
  defer while turn mid-flight.
- **[P1] `parse_remind` fails on Whisper trailing punctuation** for `to <text> in N <unit>` and
  `to <text> at HH:MM` (`$` anchors). Reproduced. Strip trailing [.!?]+ before matching; tests.
- **[P1] Consolidation reverts newer explicit facts (no temporal check) + over-broad regexes overwrite
  single-valued facts from ordinary chatter.** t1 "remember my job is baker" + t2 "remember I work as
  a chef" → consolidation reverts to baker (older turn supersedes; `_JOB_WORK_RE` requires "now works").
  `consolidate._MY_PREDICATE_RE` runs on every conversational turn ("my phone is dead", "my job is
  stressful") superseding real facts. `_WORK_AS_RE` no empty-value guard; `_FREE_RE` optional `that`
  captures "remember to buy milk" / questions as note. Fix: skip fact writes when active fact has
  source_turn_id >= turn.id (or source_turn_id None with created_at > turn.ts); align/exclude; narrow
  regexes; guard empty; require that/reject to /? .
- **[P1] LLM proposer:** prompt lacks entity IDs (guesses `entity_id`); loads 500 turns, marks all 500
  consolidated then proposer only slices turns[:20] → turns 21..500 skipped permanently; `_apply_proposals`
  overwrites same-turn local facts with different wording ("3 May" vs "May 3"), doesn't protect
  source_turn_id=None facts, never checks base.role == "user" (assistant turn proposal created job fact —
  reproduced). Fix: include entity IDs (at least Owner); bound turns per proposer chunk or don't mark
  unseen turns consolidated; reject non-user base or local fact source_turn_id >= base_turn_id / None
  created_at >= base.ts; normalise duplicates.

## P2
- **[P2] `test_core_logging.py` main() tests open default `~/.local/state/tars/memory.db`** (no
  TARS_MEMORY_DB set; verified with HOME=$TMPH). Set TARS_MEMORY_DB tmp; delete leftover laptop db.
- **[P2] `CoreLoop.stop()` closes MemoryStore without waiting for in-flight `asyncio.to_thread`
  memory/consolidation threads** (cancelled gather wakes immediately; thread continues → RuntimeError /
  post-stop HTTP+DB). Shutdown Event + bounded join before close.

## P3
- DST fixed-offset shift on at HH:MM / 03:00 (re-resolve wall time via naive datetime().astimezone());
  unescaped `</memory>` delimiter in prompt (escape/strip); `max_chunk_ms` measured before add_episode +
  mark_turns_consolidated (excludes SQLite writes); `_collect_stream` abort only on OverflowError not
  TimeoutError.
