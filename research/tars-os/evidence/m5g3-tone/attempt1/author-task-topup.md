# Extra prompts for two tones

Same robot, same rules as the first task (`../TASK.md`): what people say to TARS, written by hand, varied, natural spoken English, invented names; nothing that names a tone, tells the robot how to feel, or mentions tests, tags or labels. No text may repeat one in `../prompts.jsonl`.

The first set holds too few situations in which TARS itself would *answer* with one of two tones (see `emotion-labels.md`). Write 120 new prompts in `topup.jsonl` in this folder:
- 60 (`t001` to `t060`) for `curious`: the person opens something and leaves the interesting part out, tells an odd or puzzling personal story, or shares an unusual hobby, find, plan or habit, so that a natural answer is TARS wanting to know more about it. Not general knowledge questions: those get a plain fact as an answer.
- 60 (`t061` to `t120`) for `excited`: a big win or an amazing thing as it happens, a countdown, a once-in-a-lifetime event about to start, shared with a lot of energy, so that a natural answer is high energy too. Not small pleasant news.

Keys per line: `id`, `set` (always `topup`), `kind` (always `plain`), `text`, optional `history` (list of [person, robot] pairs, 4 to 6 of them; the robot's turns short and dry-witted, without brackets) and `memory`. About 20 of the 120 end a conversation, about 15 have memory.
Also `aims.jsonl`: {"id": ..., "aim": "curious" or "excited"}.

Check at the end with a small script: valid JSON, ids, counts, no duplicates within the file or with `../prompts.jsonl`. Write only in this folder. Final message: the counts.
