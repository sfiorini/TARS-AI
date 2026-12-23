# M5-G plan amendment A6 review R3 — Reviewer 1 (Sonnet)

# A6 plan review, Reviewer 1, round 3

I reviewed `git diff 90ff856..main` against the source at `main`, read-only. `rep2.py` and `rep3.py` reproduce the §7 figures. There are no P0 or P1 findings.

## Round 2 findings

| Finding | Status |
|---|---|
| Delay gate could not fail on the buffered path and missed slower replies (both P1) | Resolved. It now times request start to the first clause sent to TTS, paired, on the configured path. See the P2 below. |
| Provider logs may contain a tag (Sol P1, declined) | The reason holds. §2 states the exclusion, and I found no log viewer under `src/` that would put logs on a web page. |
| Web prompts might never use a tool; denominators (Sol P1) | Resolved. A web reply counts only if a tool ran, at least 15 must, and a failed or untagged prompt scores as invalid. |
| Scorer and filter disagreed; whitespace stopped the filler; rescan (Sol P2) | Resolved. |
| Source not closed; two readings of "valid"; truncated tag (Sonnet P2, P3) | Resolved by `aclose`, `well_formed` and the new `strip_tone_tags` definition. |

§2, §3, §6 and `docs/emotion-labels.md` agree. The tool-continuation test can be run, because intermediate assistant text does go into the next request (`llm.py` `_append_web_tool_results`).

## Non-blocking

**[P2] The delay rule is weaker than its description**
- **Section:** §3 "Delay, end to end".
- **Claim:** "That fails a real slowdown and does not fail on noise."
- **Analysis:**
  - With the interval just under 0.5 s wide and required to have its lower end at or below 0.15 s, a true added delay of about 0.4 s still passes about half the time. Only slowdowns well above that fail reliably.
  - If the interval is still 0.5 s or wider at 240 pairs, "must be narrower" reads as a fail, so noise alone can fail the gate.
- **Evidence:** The rule's own arithmetic, assuming a half-width of about 0.25 s. Probe 2 had a width of 0.495 s at 64 pairs.
- **Recommendation:** Say what size of slowdown the gate can detect, and what happens if the interval is still too wide at 240. A limit on the upper end would be stricter if that is what you want.
- **Confidence:** High.

**[P3] Pair procedure details**
- **Section:** §3 "Delay" and "Character".
- **Analysis:** The plan does not say:
  - how the 120 prompts, or the 40 character pairs, are chosen;
  - what happens to a pair when one side fails;
  - that each side starts from the same history and memory state. Otherwise the second run can see the first run's exchange.
- **Recommendation:** Choose both sets at random with a seed fixed before the run. Replace failed pairs, and reset state for each side.
- **Confidence:** High.

**[P3] Label agreement for prompts with no reply**
- **Section:** §3 "Counting" and "Labels".
- **Analysis:** Each prompt is "one entry in every denominator", but a prompt that failed twice has nothing to label.
- **Recommendation:** Say whether it counts as a disagreement or is left out of the 75 % agreement figure.
- **Confidence:** Medium.

SIGN-OFF: APPROVED
