# Plan review — web auto-mode tools availability fix (gpt-6.3-astra medium)
R1: REJECTED — plan must distinguish payload availability from model invocation; capability-
conditional/result-aware policy note; explicit D24 legality/compat matrix + diagnostics; concrete
test migration list; describe incomplete-call invariant accurately; stronger live acceptance.
R2: APPROVED with 3 non-blocking notes (folded into lock): migrate test_web_tool_loop :372
(complete web_search function call under Chat auto) and :756 (generic unsupported-tool rejection
propagates without caching/retry; keep mixed fallback on another wire); distinguish native-only
vs auto assertions and qualify dedicated-key rule (when direct tools effectively enabled;
capability-off exempt); require web_turn_provenance only for successful lookups with recordable
metadata (failed attempts recorded via request/error evidence separately). Owner directive
2026-12-19: plan reviewed by Astra until approved, then usual drill.
