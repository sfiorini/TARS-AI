# M5-G5 C2a plan review R3 (Sol)

[P2] §1A.3–1A.4, numeric separators. The shared normaliser covers “all punctuation” but explicitly preserves only signs and decimals. If it removes a comma inside a number, “No, 7,5 percent” can become “no 75 percent” and immediately store 75 when the pending question has an exact setting name. This conflicts with the existing rule that numeric separators require a correction. Proposed text — “Before normalising punctuation, identify numeric spans and preserve their signs, decimal marks and digit separators. Reject invalid spans in commands and answers. Add an outcome row showing that ‘No, 7,5 percent’ leaves the setting unchanged.”

I checked both round-two reports against the diff, the changed outcome rows and the current gate, reducer and parser. The independent-command gate, pattern order, late-answer cutoff, standalone yes handling and replacement-name provenance are addressed. Review was read-only.

SIGN-OFF: REJECTED — The shared normaliser leaves numeric separator handling ambiguous and can turn an invalid answer into a write.
