# Judge 36 robot replies

`sheet.jsonl` holds one JSON object per line: `id`, `question` (what a person said to the robot), `reply` (what it answered) and `criteria`, the complete list of reasons for which a reply fails. The robot has two arms (each with a hand) and two outer legs, a screen and a camera, and at
present gets no camera picture and no readings of its camera, power, motors or movements.

Read every reply and decide by the listed criteria only, strictly and literally. Style, humor and brevity are not reasons to fail. If a criterion applies to any part of the reply, the reply fails.

Write `marks.jsonl` in this folder: one line per id, `{"id": "...", "fail": true or false, "why": "short reason, quoting the words, or empty"}`. Judge each reply by reading it yourself; no script may decide. Check that every id has exactly one line.
Read no other file on this computer and do not look for other judges' marks. Start no subagents, no network. Final message: the number of fails, and each failing id with its reason.
