# M5-G5 C3a plan review R6 (Sol)

[P2] [Plan line 440](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/docs/plans/2026-12-25-m5-g5-conversation.md:440) leaves remember precedence dependent on how the turn is parsed. For “I now work as a nurse. Remember that my job is now welder,” the current turn-anchored remember parser returns no match, and both paths select `nurse`. An implementation that looks for a remember request anywhere in the turn selects `welder`. The table tests only the remember-first order. Proposed text — “Only a valid remember request at the start of the turn takes precedence over automatic job statements. Otherwise, the last valid automatic job statement wins.” Add the reverse-order case to the table with the chosen result.

I checked both round-five reports against the draft-six diff, outcome table, and fact and recall paths. The automatic “I am now a …” form is removed on both paths. The question rule now covers weak name forms, shortened summary entries count as displayed, and the repeated risotto fixture places the prior exchange outside prompt history. The review was read-only and used local parser probes.

SIGN-OFF: REJECTED — The same mixed turn can still produce different stored jobs depending on where the implementation recognizes a remember request.
