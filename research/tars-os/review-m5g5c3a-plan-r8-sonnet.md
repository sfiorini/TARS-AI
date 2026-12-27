# M5-G5 C3a plan review R8 (Sonnet)

**Plan review, M5-G5 C3a, round 8 (diff `697bd24..b99c15c`, section 3A)**

No P0, P1 or P2 findings.

**Round 7 closure**
- **Sonnet P2 (are the limits on X applied before or after trimming): closed.** There is no automatic job form any more, so there is no X.
- **Sol P2 (temporary assignments could replace the job): closed**, for the same reason.
- **Sol P2 (where a "remember" request ends): closed by a written decision.** Today's `parse_remember` runs on the whole turn. In the code, "my job is now nurse. I live in Austin" is cut to "nurse". With a later "?", the job value is refused and nothing falls through to the note rule. The third case in the new table row matches this.
- **Sonnet P3s (wording of the job line): no longer apply.**

**[P3] Plan line 442: the consolidation repeat is described more narrowly than the code.**
- **Reason:** "its present repeat for remembered standing preferences" covers less than `consolidate.py`, where `_declarative_fact` repeats every core-tier remember fact (name, age, birthday, job and standing preferences).
- **Case:** the live write of "Remember that my job is now nurse" fails. Today consolidation saves it later. A builder who narrows the repeat to preferences would not.
- **Why not P2:** "stays exactly as it is" and "present" already point to unchanged behaviour.
- **Proposed text:** "consolidation keeps its present repeat of core-tier remember facts (name, age, birthday, job, standing preferences)."

**[P3] Plan lines 442 and 463: a remembered location now replaces the old one with whatever follows it.**
- **Case:** Dallas is stored and the owner says "Remember that my location is Austin. I like tea." The unchanged parser gives the location "Austin. I like tea". Because location now has one value, that replaces Dallas, and no "likes" fact is made. Only job values are cut at the full stop.
- **Why not P2:** the owner asked for the change, the saved note reads the value back, and saying it again fixes it.
- **Proposed text:** "Accepted: a remember request takes the rest of the turn as its value (job excepted)."

**[P3] Plan line 441: documentation of the removed forms.**
- `docs/deployment.md:547-548` and the module docstrings of `memory_rules.py` and `consolidate.py` still describe `I am now a <v>` as setting the job.
- **Proposed text:** "their mentions in docs/deployment.md and the module docstrings go too."

**What I checked**
- The diff, section 3A with its outcome table, and both round 7 reports.
- `parse_remember`, `clean_job_value`, `parse_identity` and `extract_explicit` in `memory_rules.py`, the fact path in `consolidate.py`, and the live memory phase in `core.py`.
- **Consistency:** I found no contradiction from removing the job forms. The question rule, the blocked-turn rule, the table rows and the "is now" line agree.
- **Recall:** this diff does not change it, and I did not reread `recall.py`.
- **Not run:** no tests or parser probes, since the system Python (3.9) cannot import the module. The parser behaviour above comes from reading the code. I changed nothing in the checkout.

SIGN-OFF: APPROVED — the round 7 P2s are closed by removing the automatic job and keeping "remember" as it is today; only three P3 wording and documentation points remain.
