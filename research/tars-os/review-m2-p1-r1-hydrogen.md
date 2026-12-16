# M2 P1 (tars-audio) — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Verdict: **SIGN-OFF: REJECTED** — five verified P1s.

## P1
1. **`CloseSession` ignored → unbounded `capture_buffer` memory leak (OOM).** Normal closures
   (SPEAKING TtsDone in Mode.LOCKED, FOLLOW_UP expiry, GATING reject) emit `CloseSession`, NOT
   `StopCapture`. Controller ignores it → `_capturing` stays True forever in IDLE; buffer grows
   ~30 MB/min until MemoryMax kills it (~32 min), while VAD emits spurious events. `RestartAudio`
   also doesn't clear the buffer. Fix: treat `CloseSession` like StopCapture teardown; clear on
   RestartAudio; bound buffer.
2. **`EpochSource` attaches with `track=True` → a reader's exit unlinks the live writer's shm.**
   Core polls 4/s registering `/tars-audio-clock` in core's resource_tracker; core exit/restart
   unlinks the active segment (reproduced). Audio keeps writing to unlinked inode; restarted core
   gets FileNotFoundError, falls back to persisted file forever; audio close() raises.
   Fix: `track=False` (3.13+) / unregister on 3.12; guard close() unlink.
3. **`PlayAck` 30 s retry breaches 1.5 s ATTENDING** and skips startup pre-roll + turn-2+ link
   checks + bus stall (folded with deepseek P2 and thin spot). Fix: startup open+assert under the
   30 s budget so ring/clock run continuously; PlayAck verifies within a budget < 1500 ms and is
   never cached past failure.
4. **Unsynchronized backend access across threads crashes `capture_loop`; `pw-record` dies
   silently.** `read_block()` outside lock vs `close()/open()` inside lock → ValueError/EBADF/
   AttributeError kills daemon thread; shutdown join before close; dead child → `None` spin at
   50 Hz, `_linked` stays True, stderr discarded. (Same class as deepseek P1-1.)
5. **`_on_start_capture` resets `EndpointDetector` on `seed_preroll=False` (GATING resume).**
   Sets `_seen_speech=False`: a brief resumed utterance that ended before StartCapture arrives
   never emits VadSilence → hangs to EOT_CAP (15 s); or emits a duplicate SpeechStart.
   Fix: reset only when `seed_preroll=True`.

## P2
- `ensure_capture_linked` kills `pw-record` after 150 ms per retry (S1 measured 0.5–1 s connect)
  → starving its own link attempt. Keep one process alive while polling.
- core `_sync_epoch` logs FileNotFoundError traceback 4×/s when audio never ran; `last_good`
  returned without checking store advance. (deepseek P2: no tests for main(), PwRecordBackend,
  bus round-trip, real seq1!=seq2 / max_retries.)

## P3
deployment heading/typo; THIRD-PARTY D7 sentence under wrong section; `_total_48k` not reset on
RestartAudio; `_seq` unmasked; `.isdigit()` without `.isascii()`; audio main uses basicConfig.

## Adjudications
- `pw-record` deviation: **design deviation requiring explicit sign-off** — acceptable in
  principle once lifecycle/locking fixes land; update design §5.1 / plan §1.1; note lost
  SCHED_FIFO 75 on the PCM thread and 100 ms pipe chunking.
- EpochSource per-call attach: verified for writer restart, **incomplete without `track=False`**.
- `PlayAck` lock stall: thin-spot claim **rejected — promoted to P1**.
- unit not installed / no watchdog: accepted for P1.
