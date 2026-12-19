# M6 P4 R4 delta — gpt-6.3-astra (medium): APPROVED
Verified both R3 fixes; shutdown race closed (stop() first in finally, tests both stop-event and
task-cancel with 180ms receiver cleanup); unexpected async probe exception latches unverifiable
fault (traceback + latch before _running clear, OSError non-fault preserved); 3/3 mutations
killed; no new defect. Full suite 2984/7, mypy 41, ruff.
