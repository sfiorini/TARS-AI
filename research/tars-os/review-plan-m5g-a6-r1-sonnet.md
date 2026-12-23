# M5-G plan amendment A6 review — Reviewer 1 (Sonnet)

I've finished reading the plan, diff, source and probe data, and I'm writing up the review now.

# A6 plan review, Reviewer 1

I did this read-only and recomputed the probe figures from `out.json` and `mine.json`. I ran no live or network calls.

## Blocking

**[P1] The latency evidence hides that the probe's paired data misses the gate**
- **Section:** §7 A6 table; §2 latency exit.
- **Claim:** "1.42 s / 1.33 s" reads as about +90 ms, inside the ≤150 ms limit.
- **Analysis:** It compares 42 tagged prompts with a different-sized set of 14 untagged ones. On the same 14 prompts, the medians are 1.48 s tagged and 1.33 s untagged (+158 ms). The median paired difference is **+209 ms**. Both exceed the gate.
- **Also unstated:** The two arms were not interleaved. All tagged calls finished before the untagged ones started, at concurrency 4.
- **Evidence:** `tagprobe.py` `main()`; recomputed from `out.json`.
- **Recommendation:**
  - State the paired result, n=14, the large spread and the ordering. Say that latency feasibility is unshown.
  - Define the gate statistic: median of paired differences, or difference of medians.
- **Confidence:** High on the numbers. Low on the true overhead.

**[P1] The filter contract contradicts itself and leaves outputs undefined**
- **Section:** §2 `ReplyTagFilter`.
- **No delay versus split tags:** A reply not starting with `[` "passes through with no delay". A later known tag split across chunks must also be removed. That requires holding every trailing `[…` mid-reply, so both cannot be true. The 24-character hold is written only for the start.
- **Label from a later tag:** For `Sure. [happy] Great.`, "removed and ignored" gives `neutral`. "The first tag decides" and "until… a valid tag was read" allow `happy`.
- **Unfinished text:** "`[hap` at the very end is dropped" does not say what happens to a bare `[` or `[s`. These are prefixes of known tags and also ordinary text.
- **Other gaps:**
  - "Inner spaces do not matter" has no length bound against the 24-character cap.
  - "Single word" is undefined (`[1]` passes, `[sic]` is deleted).
  - Whitespace left after a removed tag is unspecified.
- **Why it matters:** A chunking-invariance property test passes for any of these readings, so it cannot settle them.
- **Recommendation:**
  - Use one rule at every position: at `[`, hold up to N characters including the brackets, then remove or release.
  - State that only a leading tag sets the label.
  - Define the end-of-stream minimum prefix and the whitespace handling.
  - Add a table of input and expected output cases.
- **Confidence:** High.

**[P1] The emotion gate can pass without proving any emotion**
- **Section:** §2 exit.
- **Claim:** An emotion with under 12 agreed replies becomes "unproven" and drops out, and there is no floor on how many must be proven.
- **Analysis:**
  - All six could be unproven and the attempt would still not clearly fail.
  - This is a realistic risk. Counts depend on how the model writes, not on what the prompt author aims for. The probe had 1 `curious`, 3 `happy` and 3 `excited` tags in 42, against 14 `amused`.
  - It is not said whether unproven classes still count in macro precision, or what precision is with zero predictions.
  - Neutral has no minimum agreed count, so neutral FP can rest on almost nothing.
  - "Selects no gesture" needs a change after the frozen commit, with no defined mechanism.
- **Recommendation:**
  - Require a minimum number of proven emotions (for example 5 of 6, including `sad` and `concerned`) and a minimum agreed neutral count.
  - Define the metrics for unproven and unpredicted classes.
  - Make the disabled-label set explicit data that the selection function reads.
- **Confidence:** High.

## Non-blocking

**[P2] Near-miss tags are spoken**
- **Section:** §2.
- **Claim:** `[very excited]`, `[happy/amused]` and `[amused, happy]` are "other bracketed text", so they pass to TTS, history and memory. `(happy)` passes too, and `**[happy]**` leaves `****`.
- **Analysis:** This conflicts with "the tag is never spoken". The probe's draft mislabelled nothing this way, but `llm.model` can change.
- **Recommendation:** At the start of a reply, also remove any short bracket that contains a known label. Otherwise record this in §6.
- **Confidence:** High on the contract, low on frequency.

**[P2] §3 never says `finish()` output is consumed**
- **Section:** §3 wiring.
- **Claim:** Only "each stream chunk goes through" the filter.
- **Analysis:** `_run_turn` flushes `buffer`, then builds `reply_text` for history, memory and the pending question. Released text must be added to both `buffer` and `reply_parts` before the tail flush, or ordinary text is lost.
- **Recommendation:** Say so, and test a reply ending in held text such as `see item [1`.
- **Confidence:** High.

**[P2] The instruction may change what TARS says, and nothing checks it**
- **Section:** §2 instruction and exit; §7.
- **Claim:** Tagged replies in the probe look more sarcastic than untagged ones.
- **Evidence:**
  - Radios in the grandfather's garage: "great way to start a fire…" tagged, "pretty cool… serious patience" untagged.
  - Band tickets and cat replies also differ, but in both arms they are jokes. This is a very small, one-run sample.
- **Analysis:** The exit scores only whether the tag matches the reply. A model that turns everything into a joke and tags it `amused` would pass.
- **Recommendation:** Compare the latency pairs' texts blind for tone or persona drift, or record it as a limit.
- **Confidence:** Low to medium.

**[P2] The label definitions are left over from A5**
- **Section:** `docs/emotion-labels.md`.
- **Claim:** The file still addresses a "training-clause author" and says to label one clause "judged from the clause alone".
- **Analysis:** A6 labels whole replies, often with several sentences in different tones. Labellers are not told whether they see the user turn or history.
- **Recommendation:** Reword it for whole replies before the freeze. Say what context labellers see and how to judge mixed replies.
- **Confidence:** High.

**[P3] The exit omits production context**
- **Section:** §2 exit; §7 "Not shown".
- **Claim:** Production inserts memory blocks and web notes as extra system messages after the instruction. Neither the probe nor the exit includes memory.
- **Recommendation:** Include synthetic memory and web notes in some acceptance prompts, or list this as unshown.
- **Confidence:** Medium.

## Checked with no finding
- **Consumers:** Filtering before `reply_parts` and `buffer` covers TTS, history, memory, pending-question detection, consolidation and the live view.
- **Web tools:** The tool loop discards text from tool-call rounds, so only the final round reaches the filter.
- **Consistency:** Clause age, the selection table, §3 and §6 agree apart from the points above. Removing the A5 inference worker is the simpler design.

SIGN-OFF: REJECTED — the latency evidence is misleading, the filter contract is self-contradictory and ambiguous, and the emotion gate can pass without proving any emotion.
