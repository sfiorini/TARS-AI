# M5-G plan amendment A6 review R5 — Reviewer 2 (Sol)

Reviewed A6 round 5 at `03710e4`. The R4 blocker is resolved. The delay gate attempts exactly 240 pairs, counts failed pairs against that cap, and checks the confidence interval once. The plan now specifies the same starting history and memory for both sides, excludes unused reserve prompts, and preserves literal brackets after a malformed tag. The offline reports reproduce the §7 figures. The whole-reply label rubric remains consistent across §2, §3, §6 and `docs/emotion-labels.md`.

- **[P2] The leak check can reject a correctly preserved bracketed word.** For raw `[sad] [sad] is the label in the note.`, §2 rule 3 removes the first `[sad]` and preserves the second. The resulting reply still begins with `[sad]`, so §3 rejects it. Check the output against the expected text after removing the leading span. Test both this case and a filter that leaves the first span in place. **Confidence verified.** [§2 grammar](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:98) · [§3 leak check](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:272)
- **[P2] The character gate needs an outcome for fewer than 40 complete pairs.** With 39 complete pairs and 201 pairs where only the tagged side answers, all 240 pairs count toward latency, but the character draw is impossible. Mark the character gate inconclusive when fewer than 40 complete pairs are available. **Confidence verified.** [§3 delay and character gates](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:277)

SIGN-OFF: APPROVED
