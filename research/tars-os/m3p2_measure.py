"""M3 P2 Pi measurements (round-1 update): embedder latency/RSS,
recall p99 idle, FTS-only p99, empty-block latency, AND recall
latency while the background EmbedderWorker is actively embedding
batches concurrently with a \u226450 ms chunked writer that indexes new
facts (Fix 1 re-measurement: the worker batch must not stall
recall behind session.run). Run: timeout 900 python measure.py
"""
import hashlib, json, statistics, threading, time
from pathlib import Path

import numpy as np

MODEL_DIR = Path.home() / "tars-os-test/models/arctic-embed-xs"
DB = Path.home() / "tars-spike/m3p2/seeded.db"
N_FACTS = 500

def rss_mb():
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith("VmRSS:"):
            return int(line.split()[1]) / 1024.0
    return -1.0

def pct(lat, q):
    s = sorted(lat); import math
    return s[max(0, math.ceil(q * len(s)) - 1)]

def stats(lat):
    return {"n": len(lat), "median_ms": round(statistics.median(lat), 2),
            "p95_ms": round(pct(lat, 0.95), 2), "p99_ms": round(pct(lat, 0.99), 2),
            "max_ms": round(max(lat), 2), "min_ms": round(min(lat), 2)}

out = {}
for name in ("model.onnx", "model_int8.onnx", "tokenizer.json"):
    f = MODEL_DIR / name
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    out[f"file_{name}"] = {"bytes": f.stat().st_size, "sha256": h}

from tarsos.embedder import SnowflakeArcticEmbedder, EmbedderWorker, build_embedder
from tarsos.memory import MemoryStore
from tarsos.recall import recall

rss0 = rss_mb()
t0 = time.perf_counter()
emb = build_embedder(MODEL_DIR)
assert emb is not None
out["session_load_s"] = round(time.perf_counter() - t0, 3)
rss1 = rss_mb()
out["rss_before_embedder_mb"] = round(rss0, 1)
out["rss_after_embedder_mb"] = round(rss1, 1)
out["rss_embedder_delta_mb"] = round(rss1 - rss0, 1)

queries = [f"what is {w} favourite animal at home number {i}" for i, w in
           enumerate(["the neighbour", "the doctor", "the teacher", "my sister", "my brother"] * 20)]
t0 = time.perf_counter(); emb.embed_query(queries[0]); out["first_query_cold_ms"] = round((time.perf_counter()-t0)*1000, 2)
lat = []
for q in queries:
    s = time.perf_counter(); emb.embed_query(q); lat.append((time.perf_counter()-s)*1000)
out["embed_query_warm"] = stats(lat)

passages = [f"person {i} has a pet number {i} and likes food number {i}" for i in range(8)]
lat = []
for _ in range(30):
    s = time.perf_counter(); emb.embed_passages(passages); lat.append((time.perf_counter()-s)*1000)
out["embed_passages_batch8"] = stats(lat)
lat = []
for t in passages * 6:
    s = time.perf_counter(); emb.embed_passages([t]); lat.append((time.perf_counter()-s)*1000)
out["embed_passage_single"] = stats(lat)

# int8 raw-session comparison (not the pinned model)
import onnxruntime as ort
so = ort.SessionOptions(); so.intra_op_num_threads = 1; so.inter_op_num_threads = 1
sess8 = ort.InferenceSession(str(MODEL_DIR/"model_int8.onnx"), sess_options=so, providers=["CPUExecutionProvider"])
from tokenizers import Tokenizer
tok = Tokenizer.from_file(str(MODEL_DIR/"tokenizer.json"))
e = tok.encode(queries[0]); ids = np.array([e.ids], dtype=np.int64)
feed8 = {"input_ids": ids, "attention_mask": np.ones_like(ids), "token_type_ids": np.zeros_like(ids)}
sess8.run(None, feed8)
lat = []
for _ in range(50):
    s = time.perf_counter(); sess8.run(None, feed8); lat.append((time.perf_counter()-s)*1000)
out["int8_raw_query"] = stats(lat)
del sess8

# seeded store
if DB.exists(): DB.unlink()
store = MemoryStore(DB, clock_synced_fn=lambda: True)
entities = [store.add_entity("person", f"Person{i}") for i in range(10)]
preds = ["pet", "allergy", "favourite_food", "works_at", "hobby"]
for i in range(N_FACTS):
    store.add_fact(entities[i % 10], preds[i % 5], f"thing number {i} details here")
out["store_facts"] = N_FACTS
out["store_db_bytes"] = DB.stat().st_size

# Tracking wrapper: records batches in flight + query calls so the
# concurrent phase can tag recalls by worker-batch state (Fix 1).
class TrackingEmbedder:
    def __init__(self, inner):
        self.inner = inner; self.lock = threading.Lock()
        self.inflight = 0; self.batches = 0; self.max_batch = 0
        self.query_calls = 0
    @property
    def dim(self): return self.inner.dim
    def embed_query(self, text):
        with self.lock: self.query_calls += 1
        return self.inner.embed_query(text)
    def embed_passages(self, texts):
        with self.lock:
            self.inflight += 1; self.batches += 1
            self.max_batch = max(self.max_batch, len(texts))
        try: return self.inner.embed_passages(texts)
        finally:
            with self.lock: self.inflight -= 1
    def in_flight(self):
        with self.lock: return self.inflight > 0

tracking = TrackingEmbedder(emb)
rss2 = rss_mb()
# Default batch_size (Fix 1: 4) — no explicit override.
worker = EmbedderWorker(store, tracking, scan_interval_s=0.2, scan_limit=128)
worker.start()
deadline = time.monotonic() + 600
while time.monotonic() < deadline and worker.embedded_count < N_FACTS:
    time.sleep(0.2)
out["worker_embedded"] = worker.embedded_count
out["worker_errors"] = worker.error_count
out["worker_dropped"] = worker.dropped_count
assert worker.embedded_count == N_FACTS, "worker did not embed all seeded rows"
rss3 = rss_mb()
out["rss_with_worker_mb"] = round(rss3, 1)
out["rss_worker_delta_mb"] = round(rss3 - rss2, 1)

recall_queries = [f"allergy thing number {i*37 % N_FACTS}" for i in range(50)] + \
                 [f"favourite animal at home {i}" for i in range(50)] + \
                 [f"where does person {i%10} work" for i in range(50)] + \
                 [f"hobby details number {i*91 % N_FACTS}" for i in range(50)]

def time_recalls(n_queries, embedder):
    lat = []
    for q in n_queries:
        s = time.perf_counter(); recall(store, q, embedder=embedder); lat.append((time.perf_counter()-s)*1000)
    return lat

out["recall_idle"] = stats(time_recalls(recall_queries, emb))
out["recall_fts_only"] = stats(time_recalls(recall_queries, None))

# --- Fix 1 concurrent phase: worker actively embedding batches
# while a writer adds facts in \u226450 ms chunks (memory_index writes
# + enqueues) and recall runs continuously, tagged by in-flight.
embed_before = worker.embedded_count
wstop = threading.Event(); chunk_count = [0]; chunk_max_ms = [0.0]; added = [0]
def writer():
    while not wstop.is_set():
        t0 = time.perf_counter()
        for i in range(5):
            n = added[0]
            fid = store.add_fact(entities[n % 10], preds[n % 5], f"concurrent thing number {n} details")
            row = store.index_row("facts", fid)
            if row is not None: worker.enqueue(row.doc_id)
            added[0] += 1
        chunk_count[0] += 1
        dt_ms = (time.perf_counter() - t0) * 1000
        chunk_max_ms[0] = max(chunk_max_ms[0], dt_ms)
        if dt_ms < 50: wstop.wait((50 - dt_ms) / 1000)
wt = threading.Thread(target=writer, daemon=True); wt.start()
lat_all = []; lat_inflight = []
deadline = time.monotonic() + 12
qi = 0
while time.monotonic() < deadline:
    q = recall_queries[qi % len(recall_queries)]; qi += 1
    was_inflight = tracking.in_flight()
    s = time.perf_counter(); recall(store, q, embedder=tracking); ms = (time.perf_counter() - s) * 1000
    lat_all.append(ms)
    if was_inflight: lat_inflight.append(ms)
wstop.set(); wt.join(timeout=10)
out["concurrent_facts_added"] = added[0]
out["concurrent_chunks"] = chunk_count[0]
out["concurrent_max_chunk_ms"] = round(chunk_max_ms[0], 2)
out["worker_embedded_delta_during_concurrent"] = worker.embedded_count - embed_before
out["worker_tracking_max_batch"] = tracking.max_batch
out["recall_under_worker_and_consolidation"] = stats(lat_all) if lat_all else {"n": 0}
out["recall_while_batch_in_flight"] = stats(lat_inflight) if lat_inflight else {"n": 0}
out["recall_idle_gate_50ms"] = "PASS" if out["recall_idle"]["p99_ms"] <= 50 else "FAIL"
inflight_p99 = out["recall_while_batch_in_flight"].get("p99_ms")
out["recall_inflight_gate_120ms"] = "PASS" if (inflight_p99 is not None and inflight_p99 <= 120) else "FAIL"

empty = MemoryStore(":memory:", clock_synced_fn=lambda: True)
lat = []
for _ in range(100):
    s = time.perf_counter(); r = recall(empty, "anything at all", embedder=None); lat.append((time.perf_counter()-s)*1000)
assert r.block == ""
out["empty_offline_block"] = stats(lat)
# Fix 8: empty-vec recall with a wired embedder must not embed.
qc_before = tracking.query_calls
lat = []
for _ in range(50):
    s = time.perf_counter(); r = recall(empty, "anything at all", embedder=tracking); lat.append((time.perf_counter()-s)*1000)
assert r.block == ""
out["empty_with_embedder_block"] = stats(lat)
out["empty_with_embedder_query_calls_delta"] = tracking.query_calls - qc_before

worker.close(timeout=10)
store.close(); empty.close()
print(json.dumps(out, indent=2))
(Path.home()/"tars-spike/m3p2/results.json").write_text(json.dumps(out, indent=2))
