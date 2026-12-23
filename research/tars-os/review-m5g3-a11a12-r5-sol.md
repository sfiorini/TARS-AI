# Plan review A11+A12 R5 (Sol)

[P3] §3 A12, step 1 and the recovery test. “Only be reviewed as aborted” overstates the evidence contract. A recovery target can be one tick above standing and the readback one tick above that target. The owner accepts the readback for review, but `_append_evidence()` records `failed` because it is two ticks from standing. Proposed wording. “Set the operation’s abort flag atomically with the runner’s recovery decision. For rehearsal and qualification, verified recovery records `aborted`. Existing failure handling still applies.” Scope the evidence assertion to those two operation types.

Both R4 findings are resolved. The limb rule handles the reported examples, including the curly apostrophe. The prototype passed all its listed examples, and I found no likely utterance that produces an unsafe result under the specified fallback. I traced `SequenceRunner.observe()` through `review_pending`, `_review()` and `_append_evidence()`. Setting the operation’s abort flag before releasing the runner lock closes the race that could record a stopped qualification as successful.

SIGN-OFF: APPROVED — Both R4 findings are resolved and the evidence wording issue is non-blocking.
