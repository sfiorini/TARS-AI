import json, os, pathlib, statistics, sys, time
# Portable: uses TARS_SRC when set, else the Pi scratch checkout.
sys.path.insert(0, os.environ.get("TARS_SRC", "/home/stefano/tars-os-test/src"))
from tarsos.memory import MemoryStore
from tarsos.memory_api import _entities_payload, _facts_payload
s = MemoryStore(":memory:")
t0 = time.perf_counter()
for e in range(100):
    eid = s.add_entity("person", f"Person{e}", disambiguator=f"tag{e}")
    for f in range(50):
        s.add_fact(eid, f"pred{f%10}", f"value {f} for entity {e}")
seed_ms = (time.perf_counter() - t0) * 1000
def bench(fn, n=20):
    xs = []
    for _ in range(n):
        t = time.perf_counter(); fn(); xs.append((time.perf_counter() - t) * 1000)
    return {"median_ms": round(statistics.median(xs), 3), "p95_ms": round(sorted(xs)[int(0.95*len(xs))-1], 3)}
print(json.dumps({
    "seed_100x50_ms": round(seed_ms, 1),
    "entities_payload_100": bench(lambda: _entities_payload(s, 500)),
    "facts_payload_50": bench(lambda: _facts_payload(s, 1, active_only=False, limit=500)),
    "entities_payload_rows": len(_entities_payload(s, 500)["entities"]),
    "facts_payload_rows": len(_facts_payload(s, 1, active_only=False, limit=500)["facts"]),
}, indent=2))
