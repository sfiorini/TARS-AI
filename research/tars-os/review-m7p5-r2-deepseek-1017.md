# M7 P5 R2 delta — deepseek-v4.1-flash-1017: APPROVED (4 P3, none blocking)

- **Date:** 2026-12-18. **Reviewer:** deepseek-v4.1-flash-1017, R2 delta round.
- **Self-review conflict disclosed:** this reviewer implemented both `467c51f` (P5) and `03eabe9`
  (the R1 fix). Independence is partial by construction; every claim below was re-derived by
  running the code from a disposable copy, and the adversarial probes target the author's own
  test design. Owner kept the reviewer crew unchanged for this round.
- **Target:** `~/Projects/TARS-OS` main `03eabe9` (`git rev-parse` = `03eabe91b9…`), delta
  `git diff 467c51f..03eabe9` (5 files: `src/tarsos/tts.py` +18/-3, `tests/test_tts.py` +105,
  `docs/deployment.md`, `docs/limitations.md`, plan record). No TARS-OS edits; `git status`
  clean at start and end. All test/mutation runs in `/tmp/r2-verify` (rsync of the tip,
  `.git`/`.venv`/caches excluded, `models/` incl. `voices/` copied read-only);
  `PYTHONPATH=/tmp/r2-verify/src` verified to shadow the editable `.pth`
  (`tarsos.__file__ == /tmp/r2-verify/src/tarsos/__init__.py`), `PYTHONDONTWRITEBYTECODE=1`
  everywhere. No deploy, no robot, no Pi writes.
- **Bottom line:** all six R1 items are fixed and pinned, qwen4's F1 false-green is closed at
  both the path-identity and the playback level, and nothing regressed. 4/4 claimed mutations
  reproduced as kills; 6 further probes of my own (4 killed, 1 killed only in compound form,
  1 inert-by-construction). Four P3 nits remain, none a correctness or coverage defect.

## R1 items re-verified

| R1 item | Status | Evidence at `03eabe9` |
|---|---|---|
| deepseek P3-1 / qwen4 **F1** — provider phrase→path wiring unpinned | ✅ fixed | `tests/test_tts.py:1903` `test_provider_keys_warms_and_rotates_each_phrase`: pins `provider._ack_paths` per phrase against `default_ack_path(...)` (`:1921`), `open()` warming both (`:1926`), and distinct round-robin PCM with zero re-synthesis (`:1930-1931`). Mutation `default_ack_path(..., configured[0])` for every phrase is now **killed** (M1), and also killed with the new guard removed (M5) — the pin is not guard-dependent. |
| deepseek P3-2 / qwen4 **F2** — no wrong-format cache test; ack guard lacks filler's `or not raw` parity | ✅ fixed | `tts.py:1830-1831` empty guard added; `tests/test_tts.py:1861` `test_wrong_format_ack_cache_fails_closed`, `:1875` `test_empty_ack_cache_fails_closed`. Both guards are load-bearing: M9 (`if params != …` → `if False`) and M6 (`if not raw` removed) each fail their named test. |
| deepseek P3-3 / qwen4 **F3** — ambient env isolation | ✅ fixed (and stronger than claimed) | autouse `_isolate_dsp_env` now clears `TARS_TTS_ACK_PHRASES` (`tests/test_tts.py:79`). Note qwen4's F3 premise was already inaccurate at `467c51f`: the same autouse fixture pins `TARS_SECRETS_FILE` to a missing tmp file (`:81`) and `secrets_path()` honours it (`src/tarsos/paths.py:33-36`), so the tests never read the host `/etc/tars`. Verified: `tests/test_tts.py` with `TARS_TTS_ACK_PHRASES='Yes?, Listening.'` exported → **209 passed / 2 skipped**, and the whole focused 5-file selection under the same ambient env → **396 passed / 2 skipped**. |
| deepseek P3-4 / qwen4 **F4** — env parsed only after a successful secrets read | ✅ fixed | `tts.py:990-992` short-circuits on `ACK_PHRASES_ENV`; the `[tts]` table is read only when the env is unset. `test_ack_phrases_valid_env_survives_broken_secrets` (`tests/test_tts.py:1773`) covers malformed TOML, non-UTF-8 and non-table `[tts]`. M4 (revert to secrets-first) **killed**. Read-only probe confirms the documented inverse: malformed env + a *valid* `[tts]` list → `("Yes?",)` (not the table), and an empty/whitespace env var → `ValueError` → `Yes?` with the warning. |
| deepseek P3-5 / qwen4 **F5** — cleanup/precedence docs incomplete | ✅ fixed | `docs/deployment.md:757` (comma form splits on every comma; JSON needed for a comma-bearing or `[`/`{`/`"`-leading phrase — matches `tts.py:942-946`), `:778` (pre-P5 `ack-<voice>-<speaker>-<hash8>.wav` orphaned — matches `tts.py:889-907`, which always appends the phrase hash), `:823`; `docs/limitations.md:62` (L36) records env-first, wrong-format/empty fail-closed and distinct-path refusal with the correct test list. Plan R1 bullet matches the code and re-derived numbers. |
| deepseek P3-6 — no duplicate-path refusal | ✅ added | `tts.py:1673-1680`; `tests/test_tts.py:1889` covers an exact duplicate and a `./`-spelled alias. M3 (guard removed) **killed**. |

## P5 requirement regression check (delta scope)

No requirement regressed. The delta touches only the ack-phrase loader precedence, the stream's
constructor guard, the cache-read guard, and tests/docs. Untouched and still green: JSON/comma
override with `≤8` phrases/`≤120` chars, whitespace collapse + casefold dedupe, per-phrase
`ack-<voice>-<speaker>-<dsp_hash8>-<phrase_hash12>.wav`, startup warm-all, deterministic
round-robin with no immediate repeat, zero-synthesis playback, explicit `TARS_TTS_ACK_FILE`
single-clip override with the rotation-disabled warning, `main()` → `build_tts_provider`
wiring. The env-first change cannot weaken a startup refusal: `load_ack_phrases` is reached only
through the fail-soft `load_ack_phrases_or_default` (`tts.py:4223`), so pre-fix a broken secrets
file produced `Yes?` + warning, never a refusal; post-fix the same setting yields the configured
env phrases instead.

## Independent commands + counts (all `/tmp/r2-verify`, venv `~/Projects/TARS-OS/.venv` 3.14.3)

| Run | Result | Claim |
|---|---|---|
| focused 5-file, `-o addopts='--strict-markers --timeout=30 --timeout-method=thread'` `tests/test_tts.py tests/test_tts_player.py tests/test_tts_channel.py tests/test_web_tools.py tests/test_web_tool_loop.py` | **396 passed / 2 skipped** (68.36 s) | 396/2 ✅ (+6 vs the 390/2 P5 baseline = 6 new test functions) |
| same selection with `TARS_TTS_ACK_PHRASES='Yes?, Listening.'` exported | **396 / 2** (68.80 s) | isolation holds (stronger than the R1 claim, which covered only `test_tts.py`) |
| `tests/test_tts.py` alone (ambient env exported) | **209 / 2** (8.38 s) | 209/2 ✅ |
| full laptop `-m pytest --timeout=30` | **2,742 passed / 7 skipped** (119.83 s), only the existing Starlette `TestClient` deprecation warning | 2,742/7 ✅ |
| `python -m mypy` (strict, pyproject) | `Success: no issues found in 35 source files` | 35 ✅ |
| `python -m ruff check .` | `All checks passed!` | ✅ |
| Pi scratch `~/tars-os-test` | **not run** — `ssh -o BatchMode=yes -o ConnectTimeout=6 tars` timed out (`tars.tailnet.ggflo.xyz:22`); the claimed 2,745/4 stays unverified this round (optional per brief; previous rounds' Pi numbers are unchanged by a delta that adds no platform-specific code) | n/a |

Baseline hygiene: an early `/tmp` run inherited the shell env without `PYTHONPATH` and imported the
editable real source (3 spurious path-assert failures); all numbers above were re-run with
`PYTHONPATH` pinned, and the real repo has no test debris (`git status` clean, no `models/*.wav`).

## Mutations — 10 killed, 1 inert (exact-anchor replace, assert count==1, green 4-node baseline before/after)

Green baseline for the 4 targeted nodes: `4 passed`; reverted: `4 passed`; pristine file restored
byte-identical at the end of every cycle.

| # | Mutation (`src/tarsos/tts.py`) | Result |
|---|---|---|
| M1 | provider `ack_paths` collapsed onto phrase 0 (`default_ack_path(..., configured[0])`, 2030) — *claimed* | **KILLED** `test_provider_keys_warms_and_rotates_each_phrase` at the `_ack_paths == expected` pin (`tests/test_tts.py:1921`) |
| M2 | `stream.ensure_ack()` removed from `open()` (2060) — *claimed* | **KILLED** same test, `assert engine.calls == list(phrases)` (`:1926`) |
| M3 | duplicate-path guard removed (1673-1679) — *claimed* | **KILLED** `test_duplicate_ack_cache_paths_are_rejected` |
| M4 | `load_ack_phrases` reverted to secrets-first (990-992) — *claimed* | **KILLED** `test_ack_phrases_valid_env_survives_broken_secrets` |
| M5 | M1 **+** M3 (collapse with the guard gone — proves the pin is behavioural, not guard-dependent) | **KILLED** same assertion; distinguishable from M1 only in the compound run |
| M6 | `if not raw: raise RuntimeError("ack cache empty")` removed (1830-1831) | **KILLED** `test_empty_ack_cache_fails_closed` (`DID NOT RAISE`) |
| M7 | `ack_pcm` round-robin forced to index 0 (1871-1874) | **KILLED** `assert first != second` (`:1930`) — the distinct-PCM arm is load-bearing |
| M8 | `ensure_ack` warms only phrase 0 (`zip` list truncated) | **KILLED** `:1926` warm pin (`['Yes?'] != ['Yes?', 'Listening.']`) |
| M9 | ack cache format guard `if params != (GRAPH_RATE_HZ, 1, 2)` → `if False` (1826) | **KILLED** `test_wrong_format_ack_cache_fails_closed` (`DID NOT RAISE`) — the new pin is not vacuous despite the guard predating P5 |
| M10 | `load_ack_phrases` falls back to the `[tts]` table on an env parse error | **INERT / survived by construction**, not a coverage gap: `_ack_phrases` independently re-checks `ACK_PHRASES_ENV` (935) and re-raises, so observable behaviour is unchanged |
| M11 | M10 **+** remove `_ack_phrases`' own env branch (935) — the shape that would actually silently substitute the table for a malformed env | **KILLED** by 13 tests, incl. `test_ack_phrases_valid_env_survives_broken_secrets`, `test_ack_phrases_malformed_env_with_broken_secrets_falls_back`, 8 `test_ack_phrases_invalid_config_falls_back_with_warning` params, `test_main_passes_loaded_ack_phrases_to_provider` |

## Findings (all P3, non-blocking)

**P3-1 — `..`-spelled cache paths bypass the distinct-path guard while L36 says "can never share
one cache path".** `src/tarsos/tts.py:1675` compares `Path` objects, and `pathlib` collapses `.`
but not `..`. Probe on the clean tip: `ack_paths=(tmp/"ack-shared.wav", tmp/"sub"/".."/"ack-shared.wav")`
is accepted (`set` size 2, `resolve()` equal). Unreachable in production — every path comes from
`default_ack_path` (≤8, phrase-hash-keyed, duplicates already casefold-deduped), so this is
API-misuse only and the doc claim holds for the supported surface. If ever touched, `resolve()` in
the guard or a one-clause doc softening is enough.

**P3-2 — the two optional phrase loaders now disagree on precedence.** `load_ack_phrases`
(`tts.py:990`) is env-first after this delta; `load_web_filler_phrases`
(`src/tarsos/web_tools.py:278-280`) is still secrets-first, so `TARS_WEB_FILLER_PHRASES` + broken
secrets falls back to the default filler while `TARS_TTS_ACK_PHRASES` survives. Both are
documented accurately (L35 vs L36) and fail soft, so this is a consistency debt, not a defect.
Correct call to leave `web_tools.py` alone in this delta (P4 code, approved 2/2); align it in a
later reviewed pass if the divergence is ever noticed in the field.

**P3-3 — env-sourced parse errors are worded as `[tts]` errors.** The shared parser's messages
hardcode `[tts] …`, so `TARS_TTS_ACK_PHRASES='["ok", 3]'` logs
`optional TTS ack phrase config unusable ([tts] ack_phrases must contain only strings)`; the
operator just edited an env var. Pre-existing in the shared parser, but this delta made the env
path parse independently of the table, so the mismatch is now reachable for every env typo.
Cosmetic (the warning prefix does name the optional TTS ack config); a source-naming parameter on
`_ack_phrases` would fix it.

**P3-4 — `test_ack_phrases_malformed_env_with_broken_secrets_falls_back`
(`tests/test_tts.py:1790`) cannot exercise its "broken secrets" half.** Under env-first the
secrets file is never read, so the test is a strict subset of
`test_ack_phrases_invalid_config_falls_back_with_warning[["ok", 3]]`. The documented
"malformed env must not silently use a valid table" semantic *is* pinned, just by different tests
(M11's 13 failures) — so this is a naming/duplication nit, not a gap. Rename or drop the
"broken secrets" arm.

## Still-open non-blocking items — judgement

- **Dedupe-then-cap ordering** (`tts.py:956-959`: the `> MAX_ACK_PHRASES` check runs before the
  casefold dedupe): **acceptable.** Nine entries containing one case duplicate are refused though
  eight unique remain; the message ("must contain at most 8 phrases") is accurate to the input and
  the failure is loud and fail-soft. Reversing the order would silently accept an over-long list.
- **Duplicated secrets reader** (`tts.py:909` vs `web_tools.py:130`): **acceptable.** Different
  tables, both strict on read/parse/type, both tested; consolidating is a refactor with no
  behavioural gain and would put P4 code back in review for nothing. See P3-2 for the one real
  cost (precedence drift).
- **No cache pruning** (a phrase/voice/DSP change leaves the previous `ack-*.wav` behind):
  **acceptable.** Growth is bounded by configuration changes, ≤8 files of ≈1 s of 48 kHz mono s16
  (≈100 KB each), and `docs/deployment.md:778` now tells the operator which names are dead.
- **Random mode absent**: **acceptable.** Round-robin/no-immediate-repeat is what the P5 spec and
  the plan's residual row ask for; the plan §5 "uniform-random (config)" idea was never a
  requirement, and L36 records the deterministic choice.

## What prevents approval

Nothing. Self-review caveat stands: the author wrote the pins being judged here, which is why the
mutation set deliberately includes shapes the author's own tests would most likely miss
(M5 no-guard collapse, M9 the pre-existing format guard, M11 the env-table fallback). All were
killed or shown inert.

## Scratch cleanup

`/tmp/r2-verify`, `/tmp/r2-home`, `/tmp/r2_mut*.py`, `/tmp/r2_m11_names.py`, `/tmp/r2_probe.py`
removed after the review. Ledger left uncommitted per brief; no other archive file touched.
