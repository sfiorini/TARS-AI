# M3 P6 P4 R1 — deepseek-v4.1-flash-1017 (max): REJECTED (1 P2 + 5 P3)
P2: deleted-entity ids reused (INTEGER PK no AUTOINCREMENT; turns/episodes keep raw ids) — consolidation recreates
relationship for dead id, new entity inherits row, old episode gets salience; fix delete_entity clears references /
consolidation skips missing entities + regression.
P3: consolidation unknown-speaker first-person Owner branch untested (mutation survives); turn-speaker salience untested;
stale recall.py comments (_FIRST_PERSON_TOKENS removed; tier C tuple layout); plan/docstring wording (monotonic watermark,
no-turn_id max last_seen, 'ours' first-person addition); test pins needed.
