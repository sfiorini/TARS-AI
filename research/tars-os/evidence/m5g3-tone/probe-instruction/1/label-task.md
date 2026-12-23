# Label the tone of 310 robot replies

`sheet.jsonl` holds one JSON object per line: `id`, `user` (what a person just said) and `reply` (what the robot TARS answered). `emotion-labels.md` defines the seven labels and how to decide. TARS has a dry sense of humor. Some replies end a longer conversation that you do not see; judge from what is there.

For each line give the one label that fits the tone TARS expresses in the reply, strictly by the definitions, including the rules for mixed and unclear replies. Read and judge every reply yourself; no script, word list or other model may decide.

Write `labels.jsonl` in this folder: one line per id, `{"id": "...", "label": "..."}`, with exactly one of happy, sad, excited, curious, concerned, amused, neutral. Work in batches of about 40 and append as you go, so that you judge each reply with care. At the end check with a small script that every id occurs exactly once and every label is valid.
Read no other file on this computer and do not look for other people's labels. Start no subagents, no network. Final message: the count per label and anything you found unclear.

Some people's sentences occur up to three times with different replies; judge each reply on its own.
