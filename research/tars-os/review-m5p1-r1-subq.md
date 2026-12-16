# M5 P1 — round 1 review, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `14e1d81..cf8e1eb`. **SIGN-OFF: REJECTED** — 2 P1, 4 P2, 5 P3 (all verified).

## P1
- **capture_raw deadline not enforced; can block forever** — `stream.read(n)` blocks until n bytes or
  EOF; live-but-silent pw-record hangs; stderr PIPE never drained; reproduced with a stream sleeping
  0.3 s returning after 0.31 s despite timeout_s=0.01. Fix: select+os.read slices (or reuse
  PwRecordBackend pattern), drain stderr, deadline authoritative per slice.
- **Cleanup deletes pre-existing rows containing the probe word, even on refused runs** — ownership
  inferred from case-insensitive substring over a 16-word list; cleanup_tagged runs in finally even
  when drive never started; demonstrated: seeded fact containing probe_word("m5-1"), run main without
  --out-dir → rc 2 and the fact was gone (delete_fact is physical). Probe words collide (crc32 % 16).
  Fix: record created ids or snapshot max ids before session, delete only rows created in-session;
  started flag skip cleanup when no session ran; operator confirmation for deployed DB deletions.

## P2
- **ambiguous counts toward --target and as false rejects; no bounded IDLE wait before baseline.**
- **Passive hours end at last transition** (inflates per-hour ~6×; zero-wake soak hours=0/
  per_hour=None; attempt windows not excluded from denominator; JSONL has no soak bounds). Write start
  marker + end row at soak exit; pass bounds; compute hours from them.
- **reminder_spoken_evidence false positive** — fired marked before dispatch; 0.1–0.5 s snapshot while
  TTS still speaking; pattern list misses `"reminder %s speak never completed"`, `"reminder %d
  synthesize send failed"`, `"reminder %d end send failed"`, `"reminder %d rollback to pending
  failed"`, `"SpeakReminder %d with no running loop"`. Include full failure vocabulary; wait bounded
  for in-flight clear/core IDLE then snapshot.
- **30 s state-file freshness precondition refuses healthy idle stack** (no heartbeat write exists).

## P3
- Gate docstring misstates what is measured: baseline read AFTER Enter and t0 taken after baseline;
  latency is an upper bound not lower-bounded by poll interval; fix wording (or take t0 before
  baseline).
- `--wav` never attempts Silero VAD (use_vad only in live branch); energy fallback always used.
- Second-speaker reporting: unlabeled counts always 0 in dry-run vs label_counts; threshold_counts
  re-implements verdict_for_similarity instead of calling it; float(sim) raises on malformed regex
  match in --from-logs.
- Voice error paths: store opened before validation (mistyped --db creates file/schema/migrations;
  --live opens/migrates deployed DB even when refused; --cleanup-only on nonexistent path creates it);
  out_file.write_text after finally uncaught if mkdir failed; clock_synced_fn=lambda True bypass
  undocumented.
- Test gaps: no same turn_id + accept state, no higher turn + non-accept; fake capture proc always
  returns full buffer (short-read/deadline untested); wav no-capture-left assertion vacuous; no
  --passive-hours/--passive-analyze through main, no refused-run cleanup ownership, pre-existing probe
  rows, stale-but-valid state precondition.
