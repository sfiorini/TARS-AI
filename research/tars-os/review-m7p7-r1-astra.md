# M7 P7 R1 — gpt-6.3-astra (medium): REJECTED (2 P2, 1 P3)
P2 production chat auto filler matrix gap: slow chat auto case used native_disabled=True; delayed
callback immediate; threshold-filler mutation for production chat auto survived 381 tests. Need
production config case (False,0.04,False,0,"auto") + delayed multi-call threshold assert.
P2 mixed-wire client-schema refusal coverage lost (same as qwen4).
P3 L34 misstates incomplete-call unconditional failure and two successful searches; raise only
when intent has neither complete calls nor text; budget is 2 attempts consumed before execution
incl failed attempts. Fix docs/record.
