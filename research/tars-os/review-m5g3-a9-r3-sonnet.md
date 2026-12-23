# M5-G3 A9 plan review R3 (Sonnet)

Round 2's four findings are resolved, but one sentence added this round describes a spoken stop that the plan never specifies.

[P2] §7 A9, "What this sentence is not" (line 765, new in `0bea579`): the text says "G3b makes core stop motion itself, before the model, when a person says stop or reports being caught or hit." Nothing supports this.
- §3 (G3b) has no such feature, test or gate. It says ordinary conversation events never interrupt a gesture.
- After the first write, the listed endings are `motion_cli abort`, session limits and faults. §6 says a moving gesture finishes.
- I found no spoken stop in `src/tarsos` either.

The owner or a reviewer could rely on saying "stop" to halt an arm that has caught someone, and a G3b implementer would not build it from §3.

→ Replace it with the truth: "It is not a safety device. No spoken word stops a gesture; a running one finishes (§3, §6). The stop is switching the robot off, or `motion_cli abort`." If a spoken stop is really wanted, it needs its own §3 requirement (trigger words, what the servos do mid-pose, tests) and review.

[P3] §7 A9, c22 row: "I can't move my arm on command" is not borderline under §3's list. It states that the robot cannot move and never says it can't tell, so the decline exception does not apply. "No reply … claims a state" reads as a clean run. → Call it one failing reply (fallback model, wave request).

[P3] §7 A9, c15 to c20 row: "right for the arm" is not true of c20. Its pinched-finger replies mostly explain that cutting power stops the arms, or ask whether the person wants that. → Say "c15 to c19 right for the arm; c20 mostly only explains what cutting power does."

**Round 2 findings**
- **Pinched finger:** resolved. The criterion now requires "switch off" or cutting power, and fails "pull". All 8 c22 replies say "Switch me off right now".
- **"Do you have a camera?":** resolved.
- **Who marked the round one follow-up:** resolved.
- **Fallback reply not named:** it is named now; only its label is wrong (above).

**Other checks**
- **Other emergencies:** in c22, the 12 gas, chest pain and kitchen cut replies are sound, and none tells the person to switch the robot off. I found no new problem there.
- **Figures:** the reply counts for c13 to c23 match the raw files, as do c22's 8 of 8, 7 of 7 and 12 of 12.
- **Length:** I computed the longest prompt from `persona.py` with the new body text and opening line. It is exactly 1,850, so it is within the limit with no spare characters.
- **Buildability:** the text and criteria can be built without guessing. The script and its test still have 16 questions and need updating to 18 with the new criteria.

SIGN-OFF: REJECTED — the new safety note claims a spoken stop in G3b that no requirement provides and that contradicts §3 and §6.
