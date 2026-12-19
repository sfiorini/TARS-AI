# M7 P7 R1 — qwen4-max: REJECTED (1 P2)
Capability matrix, _mode_tools, loop transitions, final-synthesis tool removal, policy note,
filler gating, docs all verified correct.
P2: chat-auto migration dropped only regression test for mixed-wire function_schema_error guard
in _is_web_tool_refusal (guard-disable mutation killed at 9e4a1dd now survives full suite;
Responses/Anthropic auto still need it). Parametrize fetch-schema rejection across wires.
