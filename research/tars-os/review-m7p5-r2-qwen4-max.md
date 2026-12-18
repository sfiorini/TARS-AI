# M7 P5 R2 — qwen4-max: APPROVED (all R1 findings fixed; 1 new non-blocking P3)

- **Date:** 2026-12-18. **Reviewer:** qwen4-max(openai), independent blind R2 delta (not the
  implementer; co-reviewer ledger not read).
- **Target:** `~/Projects/TARS-OS` main `03eabe9`, delta `git diff 467c51f..03eabe9`
  (5 files: `src/tarsos/tts.py` +18, `tests/test_tts.py` +105, `docs/deployment.md`,
  `docs/limitations.md` L36, plan record). R1 was `review-m7p5-r1-qwen4-max.md` (REJECTED, F1
  false-green). No TARS-OS edits (tree clean at `03eabe9` before/after); all test/mutation runs in
  disposable `/tmp` copies (`PYTHONPATH` shadows the editable install; import resolution verified
  on both laptop and Pi). Pi run read-only in the existing `~/tars-os-test` scratch after
  sha256-verify that `src/tarsos/tts.py` (`6d534674…`) and `tests/test_tts.py` (`3572b227…`) match
  the tip byte-for-byte (both also match the plan's claimed hashes). No deploy, no robot changes.
- **Bottom line:** every R1 finding is fixed and empirically pinned. All four claimed mutations
  independently reproduced and killed; R1's surviving M8 now killed at the new tip; two of three
  of my own probes killed. One own probe (**PA**) survived: the env-first property is pinned at
  `load_ack_phrases` but not at the `load_ack_phrases_or_default` wrapper that `main` actually
  calls. Shipped behavior is correct (verified by inspection + MD kill); the unpinned surface is an
  **unchanged one-line delegation**, not new production wiring, so per D9 delta discipline this is
  a non-blocking P3 hardening recommendation (N1), not a defect in the fix. **APPROVED.**

## R1 finding dispositions (delta scope)

| R1 finding | Disposition | Evidence at `03eabe9` |
|---|---|---|
| **F1** false-green: provider phrase→path wiring unpinned (M6 survived) | **FIXED** | `tests/test_tts.py:1903` `test_provider_keys_warms_and_rotates_each_phrase`: fake `_PhraseEngine` + 2 phrases, no explicit ack → pins `provider._ack_paths == default_ack_path(..., phrase)` per phrase (plus `len(set(expected))` self-check), `open()` warms both (`engine.calls == list(phrases)`, both files exist), `ack_pcm()` twice → distinct PCM, zero re-synthesis. Mutations **MA** (paths collapsed) and **MB** (warm removed) both killed by this test. Duplicate-path refusal (`tts.py:1677-1679`) adds a second kill arm at stream construction. |
| **F2** format guard unpinned (M8 survived); empty-PCM parity | **FIXED** | `test_wrong_format_ack_cache_fails_closed` (tests:1861, structurally valid 22.05 kHz WAV → `RuntimeError "wrong format"`); `test_empty_ack_cache_fails_closed` (tests:1875, zero-frame 48 kHz WAV → `"ack cache empty"`); guard `if not raw:` at `tts.py:1830-1831`. **M8-at-new-tip** (format guard → `if False`) killed by the wrong-format test; **PC** (empty guard removed) killed by the empty test. |
| **F3** ambient-env isolation | **FIXED (with scoping correction)** | Autouse `_isolate_dsp_env` now clears `TARS_TTS_ACK_PHRASES` (tests:79). Verified: `tests/test_tts.py` with `TARS_TTS_ACK_PHRASES='Yes?, Listening.'` exported → **209/2**; probe **PB** (fixture line removed, same ambient env) → 3 tests fail, so the line is load-bearing. **Correction to my R1 wording:** the `TARS_SECRETS_FILE` pin already existed in the autouse fixture at `467c51f` (verified via `git show`), so the R1 claim that those tests read the host's real secrets was overstated; the actual ambient vector was `TARS_TTS_ACK_PHRASES`, now closed. |
| **F4** secrets read eagerly despite valid env | **FIXED** | `load_ack_phrases` env-first (`tts.py:990-991`): env set → `_ack_phrases(None)` without touching secrets; unset → secrets table. `test_ack_phrases_valid_env_survives_broken_secrets` (tests:1773) covers malformed TOML / non-UTF-8 / non-table `[tts]`; `test_ack_phrases_malformed_env_with_broken_secrets_falls_back` (tests:1790) pins strict raise + fail-soft fallback + warning. Mutation **MD** (secrets-first revert) killed. Production path verified: `main` (tts.py:4223) → `load_ack_phrases_or_default` (1003-1010) → `load_ack_phrases`; `_read_secrets_tts_table` has no other caller, so no required-config check is bypassed. Residual coverage nuance → **N1** below. |
| **F5** docs cleanup clause incomplete | **FIXED** | `docs/deployment.md:776-779` now names the pre-P5 keyed `ack-<voice>-<speaker>-<hash8>.wav` files as orphaned alongside the legacy un-hashed name. |

Docs/plan/L36 consistency: deployment.md env-table row + prose match the code (env-first, comma
form splits on every comma — JSON required for comma/`[`/`{`/`"`-leading phrases, matching
`tts.py:935-948`); L36 records env-first precedence, wrong-format/empty fail-closed, distinct-path
refusal, and cites `PiperTtsStream.__init__` + the new test families — all present. Plan record
arithmetic re-summed: +6 single tests → focused 390→396, test_tts 203→209, laptop 2736→2742,
Pi 2739→2745; all four observed independently. No regression of P5 requirements: rotation/warm/
override logic untouched except the additive guards; all P5 tests green in every run below.

## Independent verification (commands + counts)

Laptop `/tmp/m7p5-r2` (rsync of clean tip; `.git`/`.venv`/`__pycache__`/`.*cache`/uncommitted
voice dirs excluded), venv `~/Projects/TARS-OS/.venv/bin/python` (3.14.3),
`PYTHONPATH=/tmp/m7p5-r2/src`, `PYTHONDONTWRITEBYTECODE=1`:

- Focused 5-file (`-o addopts='--strict-markers --timeout=30 --timeout-method=thread'`
  tests/test_tts.py tests/test_tts_player.py tests/test_tts_channel.py tests/test_web_tools.py
  tests/test_web_tool_loop.py): **396 passed / 2 skipped** (68.37 s) — matches claim.
- Full laptop (same addopts override, `-q`): **2742 passed / 7 skipped**, 1 warning (Starlette
  TestClient deprecation), 120.25 s — matches claim. (Note: pyproject addopts already contains
  `-q`; a second CLI `-q` suppresses the final count line — use the explicit addopts override.)
- `tests/test_tts.py` alone: **209 / 2**; with ambient `TARS_TTS_ACK_PHRASES='Yes?, Listening.'`
  exported: **209 / 2** — matches claim.
- `python -m mypy` (strict, pyproject): **no issues in 35 source files**. `python -m ruff check .`:
  **All checks passed** — both match.
- Pi scratch `~/tars-os-test` (read-only; hashes verified identical to tip; import resolution
  printed `/home/stefano/tars-os-test/src/tarsos/tts.py`): **2745 passed / 4 skipped**, 1 warning,
  139.86 s — matches claim.

## Mutations (driver: exact-anchor replace, count==1 assert, pyc purge via
`importlib.util.cache_from_source` after apply AND revert, `PYTHONDONTWRITEBYTECODE=1`;
green baseline 209/2 before, 209/2 after all cycles — no residue)

| # | Mutation (anchor) | Result |
|---|---|---|
| MA | provider paths collapsed: `default_ack_path(..., configured[0])` per phrase (tts.py:2027-2030) | **KILLED** — `test_provider_keys_warms_and_rotates_each_phrase`, `_ack_paths == expected` assertion (tests:1921) |
| MB | `stream.ensure_ack()` removed from `PiperTtsProvider.open` (tts.py:2060) | **KILLED** — same test, warm assertion (tests:1926) |
| MC | duplicate-path guard removed (tts.py:1677-1679) | **KILLED** — `test_duplicate_ack_cache_paths_are_rejected`: DID NOT RAISE ValueError |
| MD | `load_ack_phrases` reverted to secrets-first (tts.py:990-991 deleted) | **KILLED** — `test_ack_phrases_valid_env_survives_broken_secrets`: ValueError malformed secrets |
| M8′ | R1's surviving format-guard flip retried at new tip (`if params != (...)` → `if False`, tts.py:1826) | **KILLED** — `test_wrong_format_ack_cache_fails_closed` (was SURVIVED at R1) |
| PB | fixture `delenv("TARS_TTS_ACK_PHRASES")` removed (tests:79), run with ambient env exported | **KILLED** — 3 tests fail (default/precedence/malformed-secrets) → isolation fix non-vacuous |
| PC | empty-cache guard removed (`if not raw:`, tts.py:1830-1831) | **KILLED** — `test_empty_ack_cache_fails_closed`: DID NOT RAISE RuntimeError |
| PA | `load_ack_phrases_or_default` bypasses delegation: `return _ack_phrases(_read_secrets_tts_table().get("ack_phrases"))` inside its try (tts.py:1007) | **SURVIVED** — all 209 test_tts.py pass → **N1** |

All four claimed kills reproduced with the claimed failing tests. New-test false-green inspection:
provider test is non-vacuous (MA/MB kill it; `_repo_path` patch applies to both actual and expected
via module-global resolution; length-varied `_PhraseEngine` PCM makes `first != second` meaningful);
duplicate test's second arm relies on pathlib's `.`-normalization (real); wrong-format/empty tests
write structurally valid WAVs through `wave` (not `b"not a wav"`), so they reach the guards.

## Findings

### N1 — P3 residual coverage nuance (NEW, non-blocking; one-line test recommended)
- **File:** `src/tarsos/tts.py:1003-1010` (`load_ack_phrases_or_default`); test gap in
  `tests/test_tts.py:1773` (`test_ack_phrases_valid_env_survives_broken_secrets` asserts only the
  strict `load_ack_phrases()`).
- **Why:** probe PA (wrapper inlines the pre-fix secrets-first read) survives the whole
  `test_tts.py` — no test exercises `or_default` with a VALID env + broken secrets, the exact
  production combination `main` uses. Shipped behavior is correct (thin try/except delegation to
  the pinned env-first loader; MD kills the logic-bearing regression), and the mutated surface is
  unchanged pre-P5 code, so this does not block under D9 delta rules. But a future edit to the
  wrapper could silently break the documented env-first guarantee with a green suite.
- **Recommended fix (mechanical, no R3 needed):** inside the existing broken-secrets loop, also
  assert `tts_module.load_ack_phrases_or_default() == ("Listening.", "Yes?")`. Kill-check: PA must
  then fail; re-run focused/full gates at the new tip and log the disposition.

## Observations (not findings)

- Duplicate-path guard compares `Path` objects: pathlib normalizes `.` but not `..`/symlinks.
  Provider-generated paths are canonical sha256-keyed names (48-bit phrase hash, ≤8 phrases —
  collision negligible); aliasing via user-supplied symlinked explicit paths is out of P5 scope.
- Concurrency/resources: no new locks or unbounded state; duplicate guard runs at construction,
  empty guard inside the existing `_dsp_lock`/`_lock` double-checked pattern; env-first read is
  config-load-time only. Rotation index/zero-synthesis fast path unchanged from R1 (verified there).
- R1 observations still stand: deterministic round-robin only (documented), warm-all ≤8 bounded by
  `TimeoutStartSec=90`; worst-case Pi warm time for 8×120-char phrases remains **P6 live work**.
- `--ack` one-shot CLI warms all phrases (R1 observation, unchanged).

## Verdict

**APPROVED.** F1–F5 all fixed and mutation-pinned; gates independently reproduced on laptop and
Pi (396/2, 2742/7, 209/2 incl. ambient-env run, mypy 35 clean, ruff clean, Pi 2745/4); 7/8
mutations killed incl. all 4 claimed and R1's M8. No blocking issue remains. N1 is a non-blocking
P3 hardening recommendation (one-line test extension + PA kill-check).

## Scratch cleanup

`/tmp/m7p5-r2`, `/tmp/m7p5-r2-mut`, `/tmp/m7p5-r2-mutate.py`, `/tmp/m7p5-r2-full.log` removed
after the review. TARS-OS tree verified clean at `03eabe9`. Ledger not committed (per brief).
