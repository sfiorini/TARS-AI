# M5-G5 C1 code review R6 (Sol)

## Report

[P2] The compound-delay guard rejects clear task names that start with a digit. “Remind me in 10 minutes, 5-minute 3D printer check” stored the full task at +600 seconds on `db105d6`. On `1ad0903`, it gets the fixed refusal and stores nothing. I reproduced this in both word orders. Narrow the digit check to standalone counts and digits joined to a time unit or `to`. Add a positive test for `3D printer check` and keep the compound-delay refusal tests. [memory_rules.py:855](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/memory_rules.py:855)

Both round 5 blockers have verified regression coverage. The three compound-delay cases stored a reminder on `db105d6` and are refused on `1ad0903`. The 32,000-space detector case dropped from 3.10 s to 0.057 ms and now passes the timing assertion. The focused reminder and core outcome test files passed, and the checkout was clean.

SIGN-OFF: REJECTED — the new count guard refuses valid spoken reminders with task names such as “5-minute 3D printer check.”

## Question on the severity

The orchestrator asked Sol in the same thread, without a new commit, whether the finding falls under the brief's settled rule (a count after a delay that is not clearly part of a task is refused, spoken, nothing stored), and to keep P2 with a reason if not; it would then be fixed before the install.

## Answer (final)

The finding falls under the settled refusal rule. “5-minute 3D printer check” is plausible speech, but it has the same structure as the accepted “2-minute one-pan meal” case. The refusal is spoken and nothing is stored. I don’t see a contract basis for treating the two differently in C1.

On `1ad0903`, I verified that “Remind me in 10 minutes to do a 5-minute 3D printer check” schedules the reminder for 600 seconds later and preserves the full task, “do a 5-minute 3D printer check.”

Final severity: P3, non-blocking. This supersedes the P2 in [M5-G5 C1 code review R6 (Sol)](t3-thread://v2/dee4daaa-00e8-42a1-a085-ff0b9793d7c0/thread:delegated-task:command%3Amcp%3Ae8aec02e-9401-4562-8531-867990b1f599%3Adelegate-task%3Addd4d465-91e2-4d81-96c2-21e3535f6785).

SIGN-OFF: APPROVED — both round 5 blockers are fixed, and the remaining refusal is covered by the settled C1 rule.
