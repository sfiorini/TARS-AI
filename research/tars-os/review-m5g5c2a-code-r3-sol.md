# M5-G5 C2a code review R3 (Sol)

[P2] A sign still disappears when it touches the preceding word. With “What number should humor be?” pending, the UNKNOWN-speaker transcript “No—fifty percent” passes the gate and saves humor at 50. With no question open, “Set your humor to—fifty percent” asks “Did you mean humor 50 percent?” I reproduced both through the reducer, gate, and core. The preceding-letter check drops the em dash before tokenization, although §1A.3 defines it as a sign when it touches the number. Restrict the between-letters exception to ASCII hyphens, preserve the signed token in both grammars, and add both transcripts to the outcome table. [persona.py:451](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/persona.py:451)

The five focused test files passed at `43e3f46`, with one real-model test skipped. The owner’s recorded rows and “seventy-five” passed. Against `069a6ba`, eight of the nine new outcome rows failed, and the old trace checker accepted movement before stop. I also verified the scale-word checks and the updated STT measurement comment. The checkout stayed clean.

SIGN-OFF: REJECTED — An attached sign can still be stripped, allowing an unsigned value to be proposed or saved.
