# M3 P6 P1 R2 delta — qwen4-max (xhigh): REJECTED (new P2)
All R1 findings FIXED and independently verified. New P2: v3 migration UPDATE memory_index fires old vec-variant
trg_memindex_au referencing memory_vec before triggers reconciled to connection capability -> vec-created legacy
DB with active job/occupation pair opened enable_vec=False raises no such module: vec0 (breaks fail-soft guarantee).
Fix: install capability-matched trigger variant before v3 reconciliation UPDATEs + regression test.
