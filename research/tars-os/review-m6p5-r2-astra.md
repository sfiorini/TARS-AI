# M6 P5 R2 delta — gpt-6.3-astra (medium): REJECTED (1 P1, 4 P2, 1 P3)
P1 fd leak os.dup(directory_fd) passed to os.scandir never closed (3/list, 2/PUT → EMFILE).
P2 lone-surrogate object keys → parser error message → HTTP 500 PUT/GET.
P2 repeated unchanged saves accumulate generated poses (1000-seg clip 1001→4001 over 4 saves; hits 1MB cap).
P2 Fresh→Add blend retains baked reference offsets (new doc adds arms_ready -1; blend switch only changes string).
P2 named GET can block indefinitely on FIFO (blocking O_RDONLY before fstat).
P3 draft lookup breaks clip names inherited from Object.prototype (constructor/toString).
