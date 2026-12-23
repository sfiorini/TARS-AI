# Seven new wordings of the tone instruction compared with the present one (2026-12-23, code `b8bd65f`)

Probes, not acceptance attempts. All prompts come from attempt 1 and its top-up; replies through the real turn path on the production route, labelled blind by A Sonnet and B Sol. The same reply to the same prompt is one sheet row; `with_ids.json` joins them (`sid`). Texts are in each `probe_tone*.py`.

| Folder | Texts | Replies | Note |
|---|---|---|---|
| `1` | i0 (present), i1, i2 | 330 | one turn at a time |
| `2` | i1, i3, i4 | 354 | two runs side by side. A first run is discarded: two copies wrote one file by mistake (`overlapped-discarded.jsonl`) |
| `3` | i5, i6 | 310 | two side by side; 125 plain main prompts and 30 curious top-up prompts |
| `4` | i6 on the other 135 main prompts (web included), i7 on all 290 | 425 | two side by side |

`odds.txt` (`odds.py`): resampled chance of the emotion gates. `final.txt`: i0 (attempt 1's own replies), i6 and i7 on the same 290 prompts (`final.py`; its paths are those of the working folder). `probe2.txt`: probe 2 (`cmp2.py`).
Six of the replies in probes 2 to 4 came from `deepseek-v4.1-flash`, all others from `gemini-3.5-flash-lite`. Voice movement matching was off in all probes, on in attempt 1.
