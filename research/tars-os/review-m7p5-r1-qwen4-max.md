# M7 P5 R1 — qwen4-max: REJECTED (5 P3; one false-green requires a fix)

- **Date:** 2026-12-18. **Reviewer:** qwen4-max(openai), independent blind R1 (not the implementer).
- **Target:** `~/Projects/TARS-OS` main `467c51f` (base `59bce6c`), `git diff 59bce6c..467c51f`
  (5 files: `src/tarsos/tts.py`, `tests/test_tts.py`, `docs/deployment.md`, `docs/limitations.md`,
  plan record). No TARS-OS source edits, no branch switch, no deploy, no robot `~/TARS-OS` changes.
  All test/mutation runs in disposable `/tmp` copies (`PYTHONPATH` shadows the editable `.pth`;
  import resolution verified). Pi suite run read-only in the existing `~/tars-os-test` scratch after
  sha256-verify that `src/tarsos/tts.py` + `tests/test_tts.py` match the review tip byte-for-byte.
- **Bottom line:** the shipped code meets every P5 functional requirement (verified by inspection,
  suites, and behavioral probes). Rejection is for **F1**, a false-green coverage gap in the new
  provider wiring: an independently designed mutation collapsing all per-phrase cache paths to one
  survives the entire focused selection (390 passed). Same class as the P4 R1 false-green rejection
  (`review-m7p4-r1-deepseek-1017.md`). Fix is one small provider-level test; F2/F3 recommended in the
  same pass. Nothing else blocks.

## Requirements verification (all met by the code)

| Requirement | Status | Evidence |
|---|---|---|
| `TARS_TTS_ACK_PHRASES` JSON/comma overrides `[tts].ack_phrases`; default `["Yes?"]` | ✅ | `tts.py:931-985`; tests `test_ack_phrases_env_accepts_json_and_comma_lists`, `test_ack_phrases_secrets_table_and_env_precedence`; mutation M9 killed. Corner: malformed secrets + valid env falls back to default (F4, P4-parity). |
| Fail-soft on empty/invalid/unreadable/malformed; strict loader stays strict; ≤8 phrases, ≤120 chars, whitespace collapse, casefold dedupe, reject non-string/empty/control | ✅ | `tts.py:931-1003`; 8 invalid-config params + malformed-secrets test; mutations M3/M7/M10 killed. Mirrors P4 `web_tools.py:245-303`. |
| Per-phrase cache `ack-<voice>-<speaker>-<dsp_hash8>-<phrase_hash12>.wav`, gitignored; missing regenerates only that phrase; corrupt fails closed | ✅ | `tts.py:889-907` (sha256[:12]); `.gitignore:10` `/models/ack*.wav`; warm/missing/corrupt tests; M1 killed; M8 probe confirms format guard raises (test gap F2). |
| Startup warms every phrase once; deterministic round-robin, no immediate repeat ≥2; zero-synthesis ≤80 ms path | ✅ | `ensure_ack` `tts.py:1774-1790` via `open()` 2044; `ack_pcm` 1839-1862 (index advance + dict fast path under `_lock`); `play_ack` 2196 calls `ack_pcm()` → rotation reaches wake/tap; M2/M4 killed; rotation test non-vacuous (`_PhraseEngine` length-varied PCM, `FakeDsp` resample, `_trim_clip` preserves length delta). |
| Explicit `TARS_TTS_ACK_FILE`/`ack_path` wins as single clip, disables rotation, warns when phrases configured; docs L36 | ✅ | `tts.py:1983-2003`; `test_explicit_ack_file_override_wins_and_disables_rotation`; M5 killed; `docs/limitations.md:62` (L36), `docs/deployment.md:751-776,815-816`. |
| Wiring `build_tts_provider`/`main`; injected fake-engine/provider tests still correct | ✅ | `tts.py:2068,2083-2084,4206-4207`; `test_main_passes_loaded_ack_phrases_to_provider`; all pre-existing provider/player tests green (focused 390/2; player file unchanged). |

Concurrency/resources: rotation index and per-path double-checked locking correct (`_lock` never held
across synthesis; `_dsp_lock` serializes); concurrent acks get consecutive indexes; `_ack_pcm` bounded
≤8 entries; phrase length bounded → WAV size bounded; no unbounded resource. Startup warm happens
before `READY=1` under `TimeoutStartSec=90` (WatchdogSec not yet active).

## Independent verification (commands + counts)

All in `/tmp/m7p5-review` (rsync of clean tip, `.git`/`.venv`/caches excluded), venv
`~/Projects/TARS-OS/.venv/bin/python` (3.14.3), `PYTHONPATH=/tmp/m7p5-review/src`:

- Focused 5-file selection (`-o addopts='--strict-markers --timeout=30 --timeout-method=thread'`
  tests/test_tts.py tests/test_tts_player.py tests/test_tts_channel.py tests/test_web_tools.py
  tests/test_web_tool_loop.py): **390 passed / 2 skipped** (68.8 s) — matches claim; re-run after all
  mutation apply/revert cycles: **390 / 2** (68.5 s, no residue; pyc purged via
  `importlib.util.cache_from_source` after every apply and revert).
- Full laptop suite (`-m pytest --timeout=30`): **2736 passed / 7 skipped**, 1 warning (Starlette
  TestClient deprecation), 119.5 s — matches claim.
- Pi scratch `~/tars-os-test` (read-only run; source hashes verified identical to tip):
  **2739 passed / 4 skipped**, 139.2 s — matches claim.
- Base `59bce6c` (`git archive` → `/tmp/m7p5-base`), same focused command: **370 passed / 2 skipped**
  — confirms claimed TDD baseline and +20 arithmetic (12 new single tests + 8 invalid-config params).
- `python -m mypy` (strict, pyproject): **no issues in 35 source files** — matches claim.
- `python -m ruff check .`: **All checks passed** — matches claim.

## Mutations (10 designed/run independently; 8 killed, 2 survived)

Driver `/tmp/m7p5-mutate.py`: exact-anchor replace (assert count==1) in the /tmp copy, pyc purge,
targeted pytest, revert + purge. Green baseline = the 390/2 focused run on the identical tree.

| # | Mutation (anchor in `src/tarsos/tts.py`) | Result |
|---|---|---|
| M1 | omit `-{phrase_hash}` from `default_ack_path` filename (906) | **KILLED** — 3 filename tests fail (incl. `test_ack_cache_path_includes_phrase_hash_and_dsp`) |
| M2 | `ack_pcm` index never advances (`self._ack_index = index`, 1857) | **KILLED** — `test_consecutive_acks_rotate_without_repeat_zero_synthesis` |
| M3 | `load_ack_phrases_or_default` re-raises instead of fallback (996-1003) | **KILLED** — 8 invalid params + malformed-secrets test (9) |
| M4 | `ensure_ack` warms only phrase 0 (1788-1789) | **KILLED** — warm-once + missing-regen tests (2) |
| M5 | explicit `ack_path`/ACK_FILE branch bypassed (`explicit_ack = None`, 1983) | **KILLED** — env-override + explicit-override tests (2) |
| M6 | provider per-phrase paths collapsed: `(default_ack_path(..., configured[0]),) * len(configured)` (2011-2014) | **SURVIVED** — full focused selection 390 passed → **F1** |
| M7 | casefold dedupe removed (976-979) | **KILLED** — normalize/dedupe test |
| M8 | ack cache format guard `if params != (GRAPH_RATE_HZ, 1, 2)` → `if False` (1812) | **SURVIVED** — all 203 test_tts.py pass → **F2** (pre-P5 guard) |
| M9 | env precedence swapped (`... and value is None`, 935) | **KILLED** — secrets/env precedence test |
| M10 | control-char guard removed (965) | **KILLED** — control-char invalid param |

The implementer's claimed 5/5 kills were independently reproduced (M1–M5 correspond); M6–M10 are
additional adversarial checks. **Behavioral probes on the clean copy** (`/tmp/m7p5-probe.py`) prove
both survivals are test-only gaps, not code bugs:
- M6 probe: `PiperTtsProvider(engine=_PhraseEngine(), dsp=FakeDsp(), ack_phrases=("Yes?","Listening."))`
  generates two DISTINCT paths equal to `default_ack_path(..., phrase)` per phrase; `open()` warms
  both files; `ack_pcm()` rotation serves distinct PCM and cycles correctly.
- M8 probe: a structurally valid 22050 Hz mono s16 WAV raises
  `RuntimeError: ack cache wrong format (22050, 1, 2) ... (expected 48000 Hz mono s16)`.

## Findings

### F1 — P3 false-green (REQUIRES FIX; the rejection reason)
- **File:** `src/tarsos/tts.py:2011-2014` (provider per-phrase path generation); test gap in
  `tests/test_tts.py` (multi-phrase tests at 1689-1697 `_ack_stream`, 1791, 1806, 1816, 1827 all
  construct `PiperTtsStream` directly with explicit `ack_paths`; 1854 pins only the override branch).
- **Why:** mutation M6 (all phrases share phrase 0's cache path, length still matching) survives the
  entire focused 5-file selection — 390 passed. Nothing pins the provider's phrase→path mapping, the
  core new production wiring (`main` → `build_tts_provider` → provider → stream). A regression here
  would silently serve one phrase's audio for every rotation slot (in-memory dict keyed by `Path`
  collapses; on-disk files overwrite each other) with a green suite. Probe confirms shipped code is
  correct — this is coverage, not correctness. Precedent: P4 R1 rejected for the same class
  (surviving-mutation false-green, `review-m7p4-r1-deepseek-1017.md`).
- **Required fix:** one provider-level test: fake engine + `ack_phrases=("Yes?","Listening.")`, no
  explicit ack → assert `_ack_paths` are two distinct paths equal to `default_ack_path(voice, speaker,
  dsp_config, phrase)` per phrase; then `open()`/warm and assert `ack_pcm()` rotation yields distinct
  PCM with zero extra synthesis (double-armed: kills M6 at construction and at playback). This also
  exercises the `or len(configured) > 1` fake-engine arm, currently never taken with >1 phrase.

### F2 — P3 pre-existing test gap (non-blocking; recommend fixing in the same pass)
- **File:** `src/tarsos/tts.py:1812` (ack cache format guard).
- **Why:** M8 (`if False:`) survives all 203 `test_tts.py` tests — no test writes a structurally
  valid WAV with wrong rate/channels/sample width (corrupt tests use `b"not a wav"`, which dies at
  `wave.open`). Guard predates P5 (diff only renamed the path variable), so not a P5 regression;
  probe confirms it works. Related hardening: the filler guard at 1892 also rejects empty PCM
  (`or not pcm`); the ack guard does not — a valid 0-frame WAV would be served as a silent ack.
- **Fix (optional but cheap):** add a wrong-format (and optionally 0-frame) cache test; consider
  `or not raw` parity with the filler guard.

### F3 — P3 test isolation (non-blocking; recommend fixing in the same pass)
- **File:** `tests/test_tts.py:1700-1703` (`test_ack_phrases_default_is_yes_when_unset`); also the
  env-parsing tests at 1705, 1715.
- **Why:** they do not pin `TARS_SECRETS_FILE`, unlike the P4 reference
  (`tests/test_web_tools.py:86-87` monkeypatches to a missing tmp file). They read the host's real
  `/etc/tars/secrets.toml`. On a host whose secrets define `[tts].ack_phrases`, results become
  environment-dependent — false-RED, or false-GREEN for the default test if the host list happens to
  be `["Yes?"]` while `DEFAULT_ACK_PHRASES` is broken. Currently green on laptop (no `/etc/tars`) and
  Pi (no `[tts]` table).
- **Fix:** monkeypatch `TARS_SECRETS_FILE` to a nonexistent tmp path in these tests (P4 pattern).

### F4 — P3 observation, P4 parity (non-blocking, optional)
- **File:** `src/tarsos/tts.py:983-985` (`load_ack_phrases`).
- **Why:** the secrets file is read eagerly even when `TARS_TTS_ACK_PHRASES` is set, so a
  malformed/unreadable secrets file + a VALID env override falls back to `["Yes?"]` instead of
  honoring the env. Identical structure to the P4 filler loader (`web_tools.py:278-280`), accepted
  2/2 at P4; fail-soft direction, logged. Not a P5 regression.
- **Optional improvement (both loaders):** read secrets only when the env is unset.

### F5 — P3 docs nit (non-blocking, optional)
- **File:** `docs/deployment.md:771-772`.
- **Why:** cleanup guidance names only the legacy un-hashed `ack-<voice>-<speaker>.wav`; the P4-era
  3-part keyed `ack-<voice>-<speaker>-<hash8>.wav` files are now also orphaned by the phrase-hash
  suffix and can be deleted. Not misleading, just incomplete.
- **Fix:** one clause mentioning the old keyed name is also stale after P5.

## Observations (not findings)

- Plan §5 floated "uniform-random … (config)" and "lazy fallback if many"; the implementation is
  deterministic round-robin only and always warms all ≤8. The implementation record and L36 document
  this; the P5 acceptance row and the review brief require round-robin/no-repeat + warm-all, which
  are met. Worst-case Pi warm time for 8×120-char phrases is unmeasured (bounded by
  `TimeoutStartSec=90` pre-READY); **P6 live verification should measure it** (L36 revisit trigger).
- `--ack` one-shot CLI now warms all configured phrases before playing one (consequence of warm-all;
  debug harness only, service playback path unaffected).
- Comma-list mode cannot express phrases containing commas or leading `[`/`{`/`"` (JSON mode covers
  those); invalid inputs fail soft with a warning — acceptable per spec.
- No false-green patterns found in the new tests themselves: rotation pins exact PCM bytes and
  controller continuation (index 1 then 0), warm pins call order/counts, missing-regen pins
  per-phrase synthesis, override pins paths + warning, main pins the loaded tuple kwarg.

## What prevents approval

Only **F1** (add the provider-level multi-phrase test that kills M6). F2/F3 recommended in the same
fix pass; F4/F5 optional. After the fix, R2 delta review can re-run M6 at the new tip plus the
focused/full gates. All functional requirements are already met; no design or correctness defect
was found in the shipped code.

## Scratch cleanup

`/tmp/m7p5-review`, `/tmp/m7p5-base`, `/tmp/m7p5-mutate.py`, `/tmp/m7p5-probe.py`,
`/tmp/m7p5-tts-clean.py` removed after the review. Ledger not committed (per brief).