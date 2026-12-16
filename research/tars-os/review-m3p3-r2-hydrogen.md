# M3 P3 — round 2 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `d60b126..e7552bb`. **SIGN-OFF: REJECTED** — 1 new P0 + 1 new P2 + 1 new P3.
R1 disposition: reminder fence PARTIAL (self-deadlock, see P0); poller IDLE FIXED; consolidation_due
FIXED; parse_remind punctuation FIXED; temporal/regex FIXED; LLM proposer PARTIAL (grounding bypass);
stop/to_thread FIXED; Owner TOCTOU FIXED; chunk/atomicity/poison FIXED; DST/abort PARTIAL (nested
delimiter); hygiene FIXED.

## New defects
- **[P0] Self-deadlock in `TtsReplyPlayer._finish_reminder` on any backend with `audible_end() != None`.**
  `_finish_reminder` passes `matches=lambda: self._reminder_matches(...)` into `_wait_audible_tail`,
  which calls `_still_live()` while already holding `self._lock` (non-reentrant `threading.Lock()`);
  `_reminder_matches` re-acquires `self._lock` → deadlock on first reminder with paced playback.
  Reproduced with `_player_with_audible_end`: `wait_idle(1.0)==False`, only ReminderFirstFrame, lock
  held. Fix: `matches=lambda: self._matches_reminder_locked(...)` (same contract as `_matches_locked`);
  add a reminder test using `_player_with_audible_end` incl. tail cancellation.
- **[P2] LLM grounding guard bypassed when `existing` non-empty** — `consolidate.py:556-557` gates
  grounding on `and not existing`; an existing `job=teacher` can be overwritten by `astronaut` from
  unrelated turn "lovely weather today". Fix: run dup/stale checks first then enforce
  `value_tokens ⊆ base_tokens` regardless of existing.
- **[P3] single-pass `_MEMORY_TAG_RE.sub` leaves nested tags intact** (nested `<memory>` payloads
  reconstruct `</memory>`). Loop to fixpoint or escape `<`/`>`.
