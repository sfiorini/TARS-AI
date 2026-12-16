# M6 P2 R3 delta confirm — iceman-contributor-free (high): APPROVED
R2 P3s confirmed FIXED (throttle async acted next frame / sync single call; overrun test enters
branch; FULL_ON decodes 0xFFF). New P3 test-evidence: throttle async test used interval=0.01 with
0.02s frames so would pass pre-fix; tightened to interval=0.05, fixed faults frame 5 (frame_count 4)
vs pre-fix frame 7; asserts frame_count==4 (commits ba05ab3 / prior).
