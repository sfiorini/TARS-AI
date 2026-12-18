# M7 P4 R3 delta — deepseek-v4.1-flash-1017: APPROVED
All 3 R2 findings closed with mutations killed against green baselines; no new defects.
- P2 auto-mode retention test/mutation: drop `or _web_tools is not None` survives now? no — killed (auto row fails on fillers); non-vacuity probe confirms 42_000 ms assertion reads real timer.
- P3 warning wording/docs: suffix stripping pinned by two tests; real malformed TOML test stronger than monkeypatch; no stale wording remains in src/tests/docs.
- P3 isinstance guard restored in both helpers; test with (None, 17) exercises each (split mutations TypeError at lines 16/33).
Informational P3 (no fix): warning text repair is string surgery rather than message contract; pinned by absence tests; revisit only if message format changes.
Gates: focused 501/2 skipped, full laptop 2716/7, mypy 35, ruff clean; 4/4 mutations independently killed (+ extra timeout probe). Scratch removed; shared checkout clean at 0e74271.
