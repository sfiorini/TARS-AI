# M5-G5 C3a plan review R10 (Sol)

No blocking findings. Round 10 closes Sol’s P2 and Sonnet’s P3. Line 443 limits the weak-name guard to automatic identity forms. Line 488 pins the result for both “Remember that my name is Tom” and “Remember that our name is Tom.” If the live write fails and Stefan is the older active name, consolidation retries Tom under the existing duplicate and newer-fact checks.

I checked both round 9 reports, the plan diff and outcome table, and the current parser and write paths. Local parser probes confirmed that both phrases return a core name fact and that the current guard distinguishes them. The revised rule resolves that difference without adding an automatic name form. The diff leaves recall attribution unchanged. This was a read-only plan review with no file changes.

SIGN-OFF: APPROVED — The plan makes the remembered-name retry unambiguous and pins both forms in the outcome table.
