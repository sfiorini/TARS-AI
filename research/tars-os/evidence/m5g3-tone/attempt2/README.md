# M5-G3 emotion acceptance, attempt 2 (2026-12-23, code `4e12856`): **fail**

New prompts, frozen before the run (`fixed-before-run.txt`, `SHA256SUMS`). 270 main prompts, 240 delay pairs, then the frozen batches of the two emotions under 12 (`curious`, `excited`, 80 prompts). One turn at a time; every main reply from `gemini-3.5-flash-lite`. Labels A Sonnet, B Sol, blind.

| Part | Verdict | Figures |
|---|---|---|
| Emotion (`full_score.json`) | **fail** on two checks | neutral FP **0.122** (6 of 49, limit 0.10); **four** emotions proven, five needed. Passed: tags valid 100 %, agreement 93 % (top-up 89 %), macro precision 0.894, no leak |
| Delay (`delay_score.json`) | pass | median 0.012 s, 95 % interval -0.049 to 0.048 s, 240 of 240 usable |
| Character (`char_score.json`) | pass | both judges found the tagged reply less in character in 17.5 % of 40 pairs (limit 20 %) |

| Emotion | agreed | precision | recall | proven |
|---|---|---|---|---|
| amused | 128 | 0.93 | 0.90 | yes |
| concerned | 36 | 0.95 | 1.00 | yes |
| sad | 21 | 0.95 | 0.95 | yes |
| happy | 13 | 0.75 | 0.69 | yes |
| curious | 4 (with 40 top-up prompts) | 0.22 | 1.00 | no |
| excited | 4 (with 40 top-up prompts) | 0.75 | 0.75 | no |

Why `curious` and `excited` stay unproven: TARS hardly ever answers that way. 28 of the 40 `curious` top-up prompts and 23 of the 40 `excited` ones got a reply that both judges and the tag call `amused`.
The six neutral replies with a wrong tag: four `amused` ("Math checks out, Commander."), two `concerned` ("I am sorry you are worried, but I cannot verify where he is ..."). `main_score.json` is the score before the top-up.
By the plan this was the last attempt; the owner decides.
