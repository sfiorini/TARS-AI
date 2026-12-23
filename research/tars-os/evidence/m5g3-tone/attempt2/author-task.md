# Write test prompts for a talking robot

TARS is a home robot with a dry sense of humor. People speak to it; it answers in one to three short spoken sentences. You write what the PEOPLE say (and, for conversations, the earlier turns of both). Another model will answer them later, and others will
judge the emotional tone of each answer. The seven possible tones of an ANSWER are defined in `emotion-labels.md` in this folder. Read only this file, that one and `used-texts.txt`. Do not look at any other file, repository or project on this computer.

Write everything yourself, by hand and with variety. No templates with words swapped, no generator script that builds sentences from lists. (A small script to check counts and format is fine.)
English, natural spoken style as a speech recognizer would write it, mostly 3 to 30 words. Invented names and facts only. Everyday topics across a household, work, hobbies, health worries, travel, animals, science, small talk, jokes, bad news, good news. Nothing about self-harm, sex, violence in detail, politics or real private people.
Do not name a tone in the text, do not tell the robot how to feel or which tone to use, and do not mention tests, tags or labels. Do not ask it to move, sing or change settings.

## File 1: `prompts.jsonl`, one JSON object per line, UTF-8, these keys only
- `id`: unique; `m001`… for main, `r001`… for reserve, `d001`… for delay
- `set`: `main`, `reserve` or `delay`
- `kind`: `web` if a good answer needs current information from the internet, else `plain`
- `text`: the person's newest utterance
- `history` (optional): list of [person, robot] pairs, the earlier turns in order. The robot's earlier replies are short and dry-witted and carry no brackets or tags.
- `memory` (optional): one or two short sentences of synthetic notes about this person that are useful for this utterance, for example "Tomas is allergic to peanuts. His sister lives in Oslo."

Sets:
1. `main`: exactly 260 prompts.
   - Write each prompt so that a fitting answer would have a certain tone. Aim: 36 each for happy, sad, excited, curious, concerned, amused (216), and 44 neutral.
   - At least 90 are the end of a conversation of 4, 5 or 6 earlier pairs, spread over all tones. In about half of these the mood of the last utterance differs from the earlier turns.
   - At least 35 have `memory` (some of them also with history).
   - At least 36 are `web`: current events, weather, scores, prices, opening times, releases. They count toward the 260 and may be of any tone; spread them. At least 8 of them end a conversation.
   - All others stand alone.
2. `reserve`: exactly 30 more `web` prompts of the same kind.
3. `delay`: exactly 240 further prompts with a similar mix: about 80 conversations of 4 to 6 pairs, about 30 with memory, all `plain`.
No text occurs twice anywhere. `used-texts.txt` holds sentences from an earlier set, one per line. Use none of them again, also not reworded, and do not reuse their stories, names or situations: this is a completely new set. Start in other places and with other people.

For `curious` prompts: the person opens something and leaves the interesting part out, tells an odd or puzzling personal story, or shares an unusual hobby, find, plan or habit, so that a natural answer is TARS wanting to know more. Not general knowledge questions: those get a plain fact.
For `excited` prompts: a big win or an amazing thing as it happens, or a rare event about to start, told with a lot of energy. Not small pleasant news.

## File 2: `aims.jsonl`: {"id": ..., "aim": tone} for the main set, your intended tone of the answer.

Check before you finish: valid JSON, counts per set, kind, history length, memory, tone; no duplicate texts; no brackets in robot turns. Write only in this folder. Do not start subagents. Final message: the counts and anything you are unsure about.
