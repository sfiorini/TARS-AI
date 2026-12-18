# M7 P5 R1 — deepseek-v4.1-flash-1017: APPROVED (0 P2, 6 P3)
Conflict of interest: this reviewer was the fallback implementer of `467c51f` (owner keeps the crew fixed).
Self-review was adversarial: 12 mutations in a disposable `/tmp` copy (10 killed, 2 survived), 16 loader/
stream probes, and provider-level probes that the suite does not cover. Nothing below blocks approval;
no shipped-code defect was reproduced — both survivors are test-coverage gaps, and probes confirm the
shipped behavior is correct today.

## P3 (non-blocking; each has a required fix)
- **P3-1 ambient `TARS_TTS_ACK_PHRASES` breaks the suite (false RED).** `tests/test_tts.py:79` clears
  `TARS_WEB_FILLER_PHRASES` but not `TARS_TTS_ACK_PHRASES`; the fixture exists precisely to stop ambient
  optional-config env from poisoning tests. Reproduced: `TARS_TTS_ACK_PHRASES="Yes?, Listening."` →
  3 failed (`..._default_is_yes_when_unset`, `..._secrets_table_and_env_precedence`,
  `..._malformed_or_invalid_secrets_fail_soft`), 200 passed/2 skipped. Fix: add the `delenv` line.
- **P3-2 provider phrase-key call site unpinned (mutation survived).** `src/tarsos/tts.py:2011-2014`
  passing `phrase` into `default_ack_path` is not covered: dropping it keeps the whole suite green (m07).
  With identical paths `PiperTtsStream.__init__` (`tts.py:1660-1665`) accepts them and `_ack_pcm` is
  keyed by path (`tts.py:1685`), so phrase 2 silently replays phrase 1's audio (probe R confirmed).
  Today's code is correct (probe: `ack-tars-5-cbf333f1-b8b7cfdf4758.wav` / `-35dbb3762cd5.wav`).
  Fix: provider-level test asserting distinct keyed paths and two warmed clips; optionally reject
  duplicate `ack_paths` in the stream constructor.
- **P3-3 startup-warm wiring unpinned (mutation survived).** Removing `stream.ensure_ack()`
  (`tts.py:2044`) from `PiperTtsProvider.open` leaves the suite green (m10) because the new tests call
  `ensure_ack()` directly. Probe shows `warm()` synthesises `['Yes?', 'Listening.']` once and rotation
  then synthesises nothing. Fix: assert warm-at-open through the provider.
- **P3-4 valid env list discarded when the secrets file is broken.** `tts.py:985` evaluates
  `_read_secrets_tts_table()` before `_ack_phrases` looks at the env, so a malformed / non-table /
  unreadable / non-UTF-8 secrets file falls back to `Yes?` even with a valid `TARS_TTS_ACK_PHRASES`
  (probes D/E/F). `docs/deployment.md:816` says "the environment overrides it" without that caveat.
  Fix: short-circuit on the env before reading the file; apply the same to the P4 sibling
  (`web_tools.py:280`) so both loaders behave alike.
- **P3-5 list-shape nits.** The 8-phrase cap runs before dedupe (`tts.py:956`): 9 entries that collapse
  to 2 are rejected instead of deduped (probe I). The comma form silently splits phrases that contain
  commas — `"Yes, one moment."` becomes two rotating phrases (probe G) — and neither
  `docs/deployment.md:756` nor `:816` says to use the JSON form for such phrases. Fix: dedupe then cap;
  one doc sentence.
- **P3-6 (housekeeping).** `_read_secrets_tts_table` (`tts.py:909`) is a near-verbatim copy of
  `_read_secrets_web_table` (`web_tools.py:130`); retired phrase cache files are never pruned (bounded
  at 8 per config, unbounded across phrase-list edits) and docs only mention the legacy un-hashed name.
  Fix: share one reader in `tarsos.paths`; one cleanup sentence.

## Requirement coverage (verified against plan P5 row + requirement 5)
Env/`[tts]` precedence, default `["Yes?"]`, ≤8/≤120, whitespace collapse, casefold dedupe, non-string/
empty/control rejection, fail-soft with warning + strict loader — all verified by probes and tests
(A–P). Per-phrase keyed cache `ack-<voice>-<speaker>-<dsp8>-<phrase12>.wav`, gitignore, independent
regeneration, corrupt-cache fail-closed — verified. Startup warm + round-robin no-repeat + zero synthesis
— verified (`[3482, 7662, 3482, 7662]` bytes, 0.0 ms cached ack while a slow clause held `_dsp_lock`).
Explicit `TARS_TTS_ACK_FILE`/`ack_path` wins as one clip, disables rotation, warns when phrases are
configured, and does not warn for a single phrase — verified, and recorded in L36 (`docs/limitations.md:62`).
`build_tts_provider`/`main` wiring verified (`main` reaching `load_ack_phrases_or_default` is pinned by
`test_main_bad_optional_filler_config_keeps_tts_available`, mutation m06 killed). Accepted deviations,
disclosed in the P5 record: deterministic rotation only (requirement 5's optional "(config) uniform-random"
is not implemented; the P5 acceptance row does not require it) and eager warm of all ≤8 phrases instead of
a "lazy fallback if many".

## Independent verification
- Focused 5-file selection (same command as the record): **390 passed / 2 skipped** (68.49 s) — matches.
- `tests/test_tts.py` alone: **203 passed / 2 skipped** — matches.
- Full laptop suite `pytest --timeout=30`: **2736 passed / 7 skipped**, 1 known Starlette warning
  (117.78 s) — matches. (Note: the record's `-q` command yields `-qq` with the pyproject `addopts` and
  hides the count line; re-run without the extra `-q` to see it.)
- `mypy --strict src/tarsos`: **35 files**, no issues — matches. `ruff check .`: clean — matches.
- Pi scratch 2739/4: **not independently verified** (this review had no robot access; laptop only).

## Mutations (12 run in `/tmp/p5rev`, green baseline 203/2, bytecode writing disabled, source restored and re-verified green)
Killed (10): m01 phrase hash omitted (4 tests); m02 rotation index fixed (1); m03 warm first only (3);
m04 explicit ACK_FILE branch bypassed (2); m05 fail-soft narrowed to `TypeError` (10);
m06 `main` uses the strict loader (1); m08 dedupe removed (1); m09 control-char check removed (1);
m11 8-phrase cap removed (1); m12 env precedence flipped (1).
Survived (2): **m07** provider `default_ack_path` called without the phrase; **m10** `open()` no longer
warms the ack. See P3-2 / P3-3.

## Notes
`docs/STATE.md:380` still lists P5 as planned while the plan record says implemented-awaiting-review —
expected until closure. Scratch copy `/tmp/p5rev` removed after the run; the shared checkout was never
edited (read-only inspection, `git status` clean at `467c51f`).
