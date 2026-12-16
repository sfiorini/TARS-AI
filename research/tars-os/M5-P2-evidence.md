# M5 P2 — dry-run on the Pi + scripts shipped

- Tree verified on Pi scratch (`~/tars-os-test`, three model dirs excluded): **1654 passed /
  2 skipped**, mypy strict 27 files clean, ruff clean. Laptop tree @ `17f3b49`: **1652 passed /
  4 skipped**, m5 tests 92.
- Scripts copied to `~/tars-spike/m5/` (`m5_always_on_gate.py`, `m5_voice_memory_check.py`,
  `m5_second_speaker.py`, `m5_long_utterance_pipe.py`); no service/unit changes; nothing deployed to
  `~/TARS-OS`; deployed DB untouched (expected `memory.db{,-shm,-wal}` only).
- **Dry-run capture (re-captured verbatim with exact CLI lines, rc and existence checks):
  `m5_p2_dryrun.txt`** (Pi, `cwd=~/tars-os-test`, `PY=.venv/bin/python`, tmp `/tmp/m5p2v2.nh5B`):
  - gate `--dry-run --out-dir <tmp>/out_gate`: plan JSON, **rc=0**, `test -e out_gate → ABSENT`.
  - voice `--dry-run --session m5-dry --out-dir <tmp>/out_voice` (no `--db`/`--live`): error JSON
    `"no --db and no --live: refusing to guess a memory DB"`, **rc=2**.
  - voice `--dry-run --session m5-dry --db <tmp>/dry.db --dry-run --out-dir <tmp>/out_voice`: plan
    JSON (`probe: harbor4373`, sentences, checks, note "dry-run opens no DB and prompts nobody"),
    **rc=0**, `dry.db ABSENT`, `out_voice ABSENT`.
  - second_speaker `--clips <tmp>/clips --dry-run --out-dir <tmp>/out_ss`: synthetic vectors
    (`synthetic: true`), counts owner=1/other=1/unlabeled=0, thresholds via verdict semantics,
    **rc=0**, `out_ss ABSENT`.
  - long_utterance `--dry-run --duration 12 --out-dir <tmp>/out_lu`: synthetic 12 s tone,
    `vad_source: energy(-40dBFS,32msRMS)`, `voiced_span_s=12.0`, `over_10s: true`, status says embed
    timing is NOT a real CAM++ measurement, **rc=0**; writes its single JSON under `out_lu`.
  - **Tmp tree after all runs (`ls -la` + `find` in the capture): only `clips/` (fixtures created by
    the test) and `out_lu/m5_long_utterance_*.json`; no gate/voice/second-speaker out-dirs, no
    dry.db.**
- **Provenance note (reviewer P3):** `5f2d031` (D21 MIT licence + M11 MkDocs plan) sits between
  `b8c028d` and the two post-approval nit commits: `df6571f` added the those three P1-R2 P3 fixes +
  the new baseline-None test (initially missing `_load`), and `17f3b49` fixed the test to load
  `m5_always_on_gate` via `_load`. No `src/`, `deploy/`, or service changes in any of them.
- **Preconditions / operational notes for M5 P3 acquired during P2 (reviewer P3):**
  - Run live scripts with **`~/TARS-OS/.venv/bin/python`** — bare `python`/`/usr/bin/python3` lacks
    `tarsos` (`ModuleNotFoundError`), and `~/tars-spike/m5/` has no sibling `src/`.
  - `m5_second_speaker.py` has **no live recording mode**: use `--clips DIR` (need a separate capture
    step: `pw-record --target echo_cancel_source` + 48k→16k decimation, files `owner_*.wav` /
    `other_*.wav`) or `--from-logs FILE` (tars-audio has no on-disk JSONL in `~/.local/state/tars/`
    and journald is volatile → export via `journalctl _UID=$(id -u) _SYSTEMD_USER_UNIT=tars-audio.service`).
    Cross-speaker `verdict` lines in tars-audio only occur when the owner wakes/taps (≥1.2 s voiced;
    WAKE/TAP overwrites the anchor) and the other speaker then talks as a same-session FOLLOW_UP; no
    anchor is enrolled at present (`turn_id=0`).
  - Debt #5 **S4 continuous-synthesis thermal rerun has no dedicated script** in `~/tars-spike/m5/`
    — still owed; track explicitly in the P3/P4 evidence (or fold into M10's 24 h soak if owner agrees).
  - `--passive-hours 30` needs a detached session (`tmux`/`nohup`/`systemd-run --user`), and
    `m5_voice_memory_check.py --live` relies on live OmniRoute reachability plus the owner waking or
    tapping before each prompted utterance (plus required `--out-dir` and either `--confirm-live-delete` [deletes its seeded rows from the
    deployed DB] or `--keep-rows`).
- Next: **M5 P3** owner-present supervised session — NOT started; waits for the owner's explicit
  "go".
