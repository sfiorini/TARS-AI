# M5-G plan amendment A5 review R2 — Reviewer 1 (Sonnet)

**Reviewer 1, A5 round 2.** All the round 1 findings are resolved, and I found no P0 or P1 problem. I reran `emo_nested.py`: the four head rows match §7 exactly. All 63 fits converged, in at most 508 iterations. I did not re-check the lexicon rows or the Pi timings.

| R1 finding | Status |
|---|---|
| Passing result selected on test data; per-set and duplicate effects hidden | Resolved |
| Acceptance set not independent; unlimited retries | Resolved (details in findings 1 and 4) |
| Embedder identity undefined | Resolved. It can be built in `embedder.py` without `core.py` |
| Training underspecified | Resolved (tie-break in finding 4) |
| Cue age circular; recall contention untested | Resolved (switch in finding 3) |
| Word-rule gestures lost; questions and thanks ambiguous | Resolved |

## Findings

**1. [P2] The label definitions do not exist / §2 Exit**
- **Claim:** The acceptance author works "from the label definitions only", but the plan gives only the seven label names.
- **Analysis:** The implementer, the author and the blind labeller could each draw the happy, amused and excited boundaries differently. Definitions written after results are seen would also be a tuning lever, and they are not on the "committed before" list.
- **Recommendation:** Write a short definition per label, with the boundary cases. Commit it before the new training data, give the same text to all three, and add it to the "committed before the set is written" list.
- **Confidence:** high.

**2. [P2] The 438 training clauses have no durable home / §2 Training data**
- **Claim:** The plan builds on "the 438 existing clauses" without saying where they are.
- **Evidence:** I found them as `emo_rows.json` in a `/private/tmp` scratchpad. I saw no copy on `main` or in `research/tars-os`, and the `claude/m5-g2-emotion` file list shows only the dev fixtures.
- **Recommendation:** Commit them, or copy them somewhere durable now, and name the path. A reboot can clear the current one.
- **Confidence:** high on the location, medium that no other copy exists.

**3. [P3] Two small mismatches / §3, §6**
- §6 says "a question gets no gesture unless it states curiosity". The §2 order lets greeting, farewell, uncertainty and thanks win first, so "Hi, how are you?" gets `talk_greet`. Say "a question matching no other word rule".
- "Emotion inference stays off until this is fixed" names no switch, and §3's gates have none. Name a default-off setting or constant. Also state the sample count and emotion load for the on/off recall measurement.

**4. [P3] Details to pin before scripting / §2, §7**
- Say how ties in minimum recall are broken. Thresholds can tie.
- Define "word-set overlap ≥0.8" (Jaccard or another measure). Say the minimum sizes also hold after near-duplicate removal, not only after disagreement removal.
- The stratified folds mix clauses one author wrote together, so the 0.65 stop rule may be optimistic. The independent acceptance set is the real control.
- §7's "beats the lexicon clearly on sets 2 and 3" is true of mean recall, not of every class. On set 2 the head is lower on happy and sad, and on set 3 on excited.

§2, §3 and §6 otherwise agree. The word rules, the neutral-on-failure behaviour and the "no `core.py` edits in G2" boundary are consistent.

SIGN-OFF: APPROVED
