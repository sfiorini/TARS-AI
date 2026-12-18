# M7 P4 R3 delta — qwen4-max: APPROVED
Verified all 3 R2 fixes on 3b9daae..0e74271 (10 files, surgical, core.py untouched):
- P2 auto-mode web retention: new param row in test_memory_core.py (auto + fake client tools + native disabled) asserts `_web_turn_enabled()`, one tool_open call, ArmTimer THINK 42_000 ms, web policy note present, exactly one filler; mutation drop `or self._web_tools is not None` killed.
- P3 fail-soft warning wording + docs: `_warn_filler_fallback` strips both refusal suffix forms; tests drive real malformed TOML via TARS_SECRETS_FILE and pin absence of "refusing to start"; deployment.md/L35/plan state filler-only tts falls back while Core still refuses when file required.
- P3 non-str secret guard restored in both helpers, signatures widened to Sequence[object]; new test covers both helpers; split mutations each killed (TypeError).
Findings: none new. Gates: focused 501/2 skipped (5-file) and 748/2 (10-file), laptop 2716/7, mypy strict 35, ruff clean; Pi not independently run; 4/4 mutations independently killed.
