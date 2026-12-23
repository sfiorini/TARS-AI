# M5-G3 emotion acceptance, attempt 1 (2026-12-23, code `b8bd65f`)

260 main prompts, 240 delay pairs, 120 top-up prompts (curious, excited); all replies from `gemini-3.5-flash-lite`, one turn at a time. Labels A Sonnet, B Sol, blind.

| Part | Verdict | Figures |
|---|---|---|
| Emotion (`full_score.json`) | **fail**, macro precision only | tags valid 100 %; agreement 93 % (top-up 88 %); neutral FP 0.093; macro precision 0.765 (needs 0.80); proven happy, sad, concerned, amused, curious; excited not (1 agreed reply) |
| Delay (`delay_score.json`) | pass | median -0.004 s, 95 % interval -0.065 to 0.058 s, 240 of 240 usable |
| Character (`char_score.json`) | pass | both judges found the tagged reply less in character in 4 of 40 |

Main error: a joke in answer to good news or a mystery is tagged `happy` or `curious`; both labellers call it `amused`. `main_score.json` is the score before the top-up.
