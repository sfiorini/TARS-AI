# M5 P2 — dry-run on the Pi + scripts shipped

- Tree verified on Pi scratch (`~/tars-os-test`, three model dirs excluded): **1654 passed /
  2 skipped**, mypy strict 27 files clean, ruff clean. Final laptop tree: 1652 passed / 4 skipped
  (m5 tests 92).
- Scripts copied to `~/tars-spike/m5/` (`m5_always_on_gate.py`, `m5_voice_memory_check.py`,
  `m5_second_speaker.py`, `m5_long_utterance_pipe.py`); no service/unit changes; nothing deployed to
  `~/TARS-OS`; deployed DB untouched (expected `memory.db{,-shm,-wal}` only).
- Dry-run raw output archived as `m5_p2_dryrun.txt`:
  - gate `--dry-run`: prints plan JSON, creates no out-dir, rc 0.
  - voice `--dry-run --session m5-dry --db <tmp>/dry.db`: refuses without `--db`/`--live` (rc 2),
    prints plan with deterministic probe + sentences + check list when given a tmp db, and **creates
    nothing** (tmp dir empty after) — no DB, no prompts, no out-dir.
  - second_speaker `--clips <tmp>/clips --dry-run`: synthetic vectors clearly marked
    (`synthetic: true`), counts owner=1/other=1/unlabeled=0, thresholds via real verdict semantics, writes
    nothing.
  - long_utterance `--dry-run --duration 12`: synthetic 12 s tone, `vad_source:
    energy(-40dBFS,32msRMS)`, `voiced_span_s=12.0`, `over_10s: true`, `status` says embed timing is
    NOT a real CAM++ measurement; writes its raw JSON to the caller out-dir.
- Post-P1-R2 P3 fixes included in this tree: `df6571f` (baseline_state `unreadable` when baseline
  None + note in console JSON; gate latency docstring sign fixed; voice live example includes
  `--confirm-live-delete`) and `17f3b49` (test loads gate module; new test
  `test_gate_classify_baseline_none_is_unreadable`).
- Next: **M5 P3** owner-present supervised session — NOT started; waits for the owner's explicit
  "go".
