# M5-G5 C2a code review R4 (Sol)

[P3] With “What number should humor be?” open, the UNKNOWN-speaker transcript “No➖fifty percent” saves humor at 50. With no question open, “Set your humor to➖fifty percent” proposes 50. The preceding-letter exception strips U+2796 before number words. Preserve the heavy minus as part of the signed token in both forms and add outcome rows for both. [persona.py:458](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/persona.py:458)

[P3] The round-three punctuation cases remain reproducible. With the same question open, “-, 50”, “-. 50” and “-(50)” each save humor at 50. The tokenizer discards the separated sign. Preserve it across those punctuation forms if they are meant to count as signed numbers. [settings_dialog.py:58](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/settings_dialog.py:58)

Five focused test files passed at `23dfcd6`, with one Parakeet test skipped. The outcome table covered the recorded transcripts, and “seventy-five” still worked as both a command value and an answer. Against the pre-fix parser, outcome rows R01 and R08 and seven dialog cases failed. The decimal and out-of-range probes produced no stored or proposed value. The checkout stayed clean. No robot testing was performed.

SIGN-OFF: APPROVED — The revised dash rule passes through the reducer, gate and core, and the remaining findings are nonblocking P3s.
