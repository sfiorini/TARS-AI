# M5-G plan amendment A5 review — Reviewer 1 (Sonnet)

**Reviewer 1: A5 plan review.** Replacing the lexicon is justified, but the case that the head can pass the gate is overstated, and the acceptance protocol isn't independent enough.

I reran `emo_fit.py` and added a nested-selection check (`/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/c6e4b2a7-8129-4b36-bb78-4c18dc01d623/scratchpad/n.py`). The embedding-head row in §7 reproduces exactly (Q vectors, l2=1e-4, threshold 0.5). I did not re-verify the three lexicon rows or the Pi timing.

The head is still clearly better than the lexicon. With settings chosen without looking at set 3, its recall there is 0.59–0.94, against 0.12–0.88. I found nothing simpler that is clearly better.

## Findings

**[P1] The feasibility row is much weaker than "somewhat optimistic"** / §7 A5
- **Claim:** The quoted row does not show that the specified procedure can meet the gate.
- **Analysis:**
  - Only 1 of the 18 settings passes all three gates, and it is the one reported.
  - At that setting, only set 2 passes on its own. Set 1 has neutral FP 0.15. Set 3 has recall 0.53/0.53/0.59/0.47/0.71/0.59.
  - Choosing l2 and threshold by cross-validation on the two training sets, as §2 requires, picked l2=1e-4 and threshold 0.35 in all three folds. Pooled neutral FP is then **0.12, which fails**, and two of the three held-out sets fail.
  - The nested objective is mine (pass the gates first, then smallest shortfall), because the plan defines none.
- **Evidence:** `emo_fit.py` output and `n.py`.
- **Recommendation:**
  - Say in §7 that 1 of 18 settings passed, give the per-set results and the nested result, and state that passing is uncertain.
  - Write the selection rule into §2: objective, grid, folds (grouped by set, duplicates kept together) and a margin on neutral FP.
- **Confidence:** high.

**[P1] The acceptance set is not independent of the training data** / §2 Exit
- **Claim:** A pass could reflect one author's style rather than performance on TARS's replies.
- **Analysis:**
  - "Written by someone other than the lexicon author" no longer constrains anything, since there is no lexicon.
  - The orchestrator wrote all 438 training clauses, chose the model on them, and also supplies the acceptance set.
  - Nine texts already appear in more than one set, so exact test sentences are in training.
  - Unlimited retries with about 15–25 clauses per class also let a marginal model pass by chance.
- **Evidence:** duplicate count from `emo_rows.json` (for example "Very funny." and "Mars has two small moons."); §7 says "one author wrote all three sets".
- **Recommendation:**
  - The acceptance set is written by an author or model that has not seen the training clauses, preferably from real or generated TARS reply clauses.
  - No normalized text may overlap training, and this is checked by a test.
  - The head, threshold and script are committed before the set is created.
  - Fix a maximum number of attempts, after which the owner decides.
- **Confidence:** high on the gap, medium on the size of the effect.

**[P2] Training is underspecified, and iteration count changes the verdict** / §2 Training
- **Analysis:** The fit is not converged. At the reported setting, 750 iterations fails the gate, while 1500, 3000 and 6000 pass. The plan pins none of iterations, learning rate, inverse-frequency class weights or the `embed_query` prefix choice (itself picked on test among the 18). "Reproduces the shipped file" also needs either committed vectors or the model, and a float tolerance across machines.
- **Recommendation:** Pin the optimizer, iterations and weighting. Fit from committed vectors, and check reproduction within a stated tolerance.
- **Confidence:** high.

**[P2] Embedder identity is incomplete and has no defined source** / §2 Asset
- **Analysis:** Vectors also depend on `tokenizer.json` and `QUERY_PREFIX`, but the head records only the model hash. `TextEmbedder` and `SnowflakeArcticEmbedder` expose no hash, and the constructor accepts `expected_sha256` overrides. So `EmotionClassifier(embedder, head)` cannot refuse a mismatched instance as written.
- **Recommendation:** Record model hash, tokenizer hash and prefix. Either add an identity property to the embedder in G2 (not `core.py`), or state that the check is against the pinned constants.
- **Confidence:** high.

**[P2] The runtime contract for G3 has two gaps** / §2 Runtime contract
- **Cue expiry is circular:** a classification cannot be late against a cue's expiry when the cue is minted only after selection. State a deadline measured from clause send.
- **Newest-wins can lose word-rule gestures:** a farewell or greeting waiting in the pending slot can be displaced by a later neutral clause, although it needs no embedding. Run the word rules synchronously first and queue only clauses that need the model. "Thanks" is also missing from the list of word rules.
- **Also for G3:** the current `clause_gesture` hook is synchronous on the event loop (`core.py`, `hook(turn_id, clause)`), so G3 must change it. Say that G3 reuses core's embedder instance, and that with no embedder (memory off) every label is neutral while the word rules still work.
- **Confidence:** medium-high.

Failure behaviour, event-loop isolation and the no-`core.py` boundary for G2 are otherwise adequate. Concurrent `session.run` is already designed for, though the 20 ms p95 was presumably measured without contention. It is worth recording one p95 while the memory worker is embedding.

SIGN-OFF: REJECTED — the only passing result was selected on the test data (the plan's own selection procedure fails the neutral-FP gate in my rerun), and the acceptance set is not independent of the training author.
