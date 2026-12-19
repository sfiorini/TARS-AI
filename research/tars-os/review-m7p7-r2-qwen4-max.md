# M7 P7 R2 delta — qwen4-max: APPROVED
Scope 9ab460b..3a803ee (6 files +78/-30 tests+docs only):
production Chat auto filler matrix row + delayed 20ms multi-call with no premature filler;
fetch-schema rejection parametrized over chat/responses/anthropic asserting propagation,
_web_search_disabled False, one request; L34/deployment wording fixed (conditional fail-loud,
two-attempt search/fetch budgets incl failed attempts). Independently killed both mutations;
full 3046/7, focused 269, mypy 42, ruff.
