# R4: Human-Like Memory System for TARS-OS (Raspberry Pi 5, 8 GB)

> **Tags:** `[verified]` = repo source, PyPI/GitHub manifests, or executed SQLite tests; `[published]` = external papers/docs; `[inferred]` = Raspberry Pi 5 (quad-core Cortex-A76, CPU-only, 8 GB RAM) estimate. Built on ARM64 checks in [`_partials-from-codex-run.md`](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md) (SQLite, ONNX Runtime, embedded Graphiti backend).

## Predecessor Diagnosis (`TARS-AI`) `[verified]`

The predecessor splits memory across [`module_memory.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_memory.py) (913 lines), [`module_hyperdb.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_hyperdb.py) (623 lines), and [`module_memory_lite.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_memory_lite.py) (756 lines). Recall often fails because:
1. `MemoryManagerLite` uses unigram Jaccard overlap (`len>=3`, minus stopwords) and drops `score < 0.05` ([`module_memory_lite.py:503-504`](/Users/stefano/Projects/TARS-AI/src/modules/module_memory_lite.py:503)), missing synonyms/paraphrases.
2. `MemoryManager` defaults `RAG.strategy='naive'` over a gzipped pickle (`{char}.pickle.gz`), loads PyTorch `all-MiniLM-L6-v2` on CPU, and filters out tool-only docs (`not doc.get('user_input')`) *after* `top_k=5` retrieval ([`module_memory.py:581-590`](/Users/stefano/Projects/TARS-AI/src/modules/module_memory.py:581)), dropping slots when tool records rank high.

## 1. Cognitive Memory Taxonomy `[published]`

Synthesizing **ACT-R** (declarative/procedural + activation decay; [act-r.psy.cmu.edu](https://act-r.psy.cmu.edu/)), **Soar** (working/episodic/semantic; [soar.eecs.umich.edu](https://soar.eecs.umich.edu/)), **CoALA** ([arxiv.org/abs/2309.02427](https://arxiv.org/abs/2309.02427)), **MemGPT/Letta** (virtual context + sleep-time compute; [arxiv.org/abs/2310.08560](https://arxiv.org/abs/2310.08560), [arxiv.org/abs/2504.13171](https://arxiv.org/abs/2504.13171)), **Generative Agents** (memory stream + reflection; [arxiv.org/abs/2304.03442](https://arxiv.org/abs/2304.03442)), and **Einstein & McDaniel** (prospective memory), TARS-OS uses seven layers:

|Layer|Cognitive Basis|TARS-OS Role|
|:--|:--|:--|
|**Working**|CoALA / MemGPT RAM|Recent `turns` tail, active speaker, robot/servo state.|
|**Episodic**|Tulving / Generative Agents|Timestamped, location/participant-tagged `episodes` + valence.|
|**Semantic**|ACT-R / CoALA / Graphiti|Entities & bi-temporal `facts` (`valid_from`/`valid_to`).|
|**Procedural**|ACT-R / Soar|Routines, learned preferences, skill triggers (`fact_type='procedural'`).|
|**Prospective**|Einstein & McDaniel|Time-, event-, or person-cued `reminders` surviving reboot.|
|**Affective**|Companion Robotics|`relationship` + `affinity_score`; modulates honesty/humor/sarcasm/discretion dials.|
|**Consolidation**|Letta Sleep-Time|Idle/nightly distillation: turns -> episodes/facts + cloud sync.|

```mermaid
flowchart TD
    IN["Utterance + Speaker/Face ID"] --> WM["Working Memory (Recent Turns + Robot State)"]
    WM --> RET["Hybrid Recall (<50 ms)"]
    EP["Episodic (episodes)"] --> RET
    SEM["Semantic + Procedural (entities, facts)"] --> RET
    PRO["Prospective (reminders)"] --> RET
    AFF["Affective + TARS Dials"] --> RET
    RET --> LLM["Token-Budgeted Prompt"]
    WM -->|"Idle / Nightly Sleep-Time"| CON["Consolidation & Contradiction Check"]
    CON --> EP
    CON --> SEM
    CON --> AFF
    CON -->|"Non-Private Only (sync_outbox)"| CLOUD["Optional Remote Archive / Graphiti"]
```

## 2. Open-Source Memory Layers (2025/2026) `[verified]`

Verdict for Pi 5 (8 GB shared with STT/TTS/vision): **Green** = local offline fit; **Amber** = partial/caveats; **Red** = impractical locally.

|Framework|Storage|Pi 5 RAM `[inferred]`|License|Local ARM64|API Shape|Temporal / ER|Verdict|
|:--|:--|:--|:--|:--|:--|:--|:--|
|**Mem0** (`2.2.1`)|`qdrant-client` (NumPy local) + SQLAlchemy|~180–350 MB+LLM|Apache-2.0|Yes w/ Ollama (v2.2.1 dropped OSS graph)|`add`, `search`, `get_all`|TTL + `entity_store`; no OSS v2 graph|**Amber**|
|**Zep/Graphiti** (`0.32.1`)|Neo4j, FalkorDB, or `falkordblite` (`_partials`)|~250–450 MB+LLM|Apache-2.0 (`falkordblite`: **SSPL-1.0/AGPL-3.0/RSALv2**)|Yes (`falkordblite` Py3.12+)|`add_episode`, `search`, `add_triplet`|Bi-temporal (`valid_at`/`invalid_at`) + fuzzy/LLM ER|**Amber** (remote best)|
|**Letta** (`0.34.12`)|SQLite / Postgres (`pgvector`)|~350–600 MB+LLM|Apache-2.0|`aarch64` wheel; heavy server|REST/SDK blocks + archival|Timestamps; no bi-temporal ER|**Red**|
|**Cognee** (`1.6.13`)|`aiosqlite` + LanceDB + Kuzu/Neo4j (145 deps)|~500 MB++LLM|Apache-2.0 (open-core)|Slow `cognify` on CPU|`add`, `cognify`, `search`|Temporal search + LLM ER|**Red**|
|**Supermemory**|Closed engine + `bge-base-en-v1.5`|~600 MB+ (`bge` ~440 MB)|SDK **MIT**; local server **proprietary** (10k Lite cap)|Prebuilt `linux-arm64` binary|REST/MCP (`memory`, `recall`)|Contradiction updates + profiles|**Red**|
|**Memobase** (`0.0.27`)|**Postgres + pgvector + Redis**|>600 MB|Apache-2.0|Needs Docker DBs|`insert`, `flush`, `get`, `add_profile`|Profile merge + decay|**Red**|
|**MemOS** (`MemTensor`)|Neo4j/Nebula + Qdrant/LanceDB + SQL|>800 MB|Apache-2.0|Multi-DB too heavy|`add`, `search`, `chat`|`validFrom`/`validTo` + conflicts|**Red**|
|**LangMem/Store** (`0.0.30`)|`InMemoryStore` / `AsyncPostgresStore`|~150 MB (no DB)|MIT|No SQLite vector store|`manage_memory`, `search_memory`|Schema updates; no bi-temporal ER|**Amber**|
|**LlamaIndex Mem.** (`0.14.26`)|`aiosqlite` / Postgres|~120 MB+vec store|MIT|Yes (29 deps)|`Memory.from_defaults` + Blocks|None native|**Amber**|
|**txtai** (`9.15.0`)|SQLite + `faiss-cpu` + `torch>=2.4`|>900 MB|Apache-2.0|Pulls PyTorch|`index`, `upsert`, `search`|None native|**Red**|
|**Morphik**|Postgres + `pgvector` + `torch` + `docling`|>1.5 GB|**BSL 1.1** (4-yr Apache; $2k/mo cap)|No (heavy vision)|FastAPI ingest/query|Doc graph; not dialogue ER|**Red**|
|**MemoryOS** (`BAI-LAB`)|JSON/Chroma/FAISS + `transformers`|>700 MB|Apache-2.0|PyTorch heavy|`add_memory`, `get_response`|Heat promotion; weak invalidation|**Red**|
|**A-MEM**|ChromaDB + `sentence-transformers` + BM25|>700 MB+LLM|MIT|Slow/heavy|`add_note`, `search_agentic`|Note linking; no `valid_to`|**Red**|
|**HippoRAG/2** (`2.0.0a4`)|`python_igraph` + dense/BM25|N/A (GPU)|MIT|**No** (pins `torch==2.5.1`, `vllm==0.6.6.post1`)|Batch KG RAG|Associative PPR; no `valid_to`|**Red**|
|**GraphRAG / LightRAG**|Parquet+LanceDB / KV+NetworkX|>1 GB / ~200 MB+LLM|MIT|`LightRAG` runs ARM64|`LightRAG`: `ainsert`, `aquery`|Entity extraction; no `valid_to`|**Red** (`LightRAG` **Amber**)|
|**Basic Memory** (`1.1.0`)|Markdown + `aiosqlite` + FastAPI + Redis SDK|~180 MB|**AGPL-3.0-or-later**|Yes|MCP note tools|No vector index or ER|**Red**|
|**Redis Agent Mem.** (`0.15.2`)|Redis + `redisvl` + FastAPI|>350 MB+Redis|Apache-2.0 (**deprecated V0**; **Redis Iris** commercial)|Needs Redis server|REST/MCP (`event_date`)|`event_date` + LLM ER|**Red**|

**Verdict:** None is **Green** on Pi 5. Build a **~400-line SQLite + FTS5 + `sqlite-vec` + ONNX Runtime core locally** (**Green**), with optional remote Graphiti/cloud consolidation.

## 3. Hybrid Split & Sync Protocol `[published]` / `[inferred]`

Inspired by **Letta** sleep-time compute ([letta.com](https://www.letta.com/blog/sleep-time-compute)) and SQLite outbox sync (**PowerSync** / **Electric**; [powersync.com](https://www.powersync.com/)), the Pi 5 SQLite DB is the **sole authoritative store** for live state; cloud is a **derived archive + async proposer**:

* **Local (Zero-Latency, Offline):** Last ~200 `turns`, owner profile + dials, `entities` + biometric anchors (`speaker_id`, `face_id`), active `facts`, pending `reminders`, hot `episodes` (<=90d), `memory_fts` + `memory_vec`.
* **Remote (Optional Cloud):** Cold `episodes` (>90d), raw transcripts, LLM reflection/consolidation (e.g. Graphiti), encrypted backups.

**Sync Sequence:**
1. **Live Write (<5 ms):** Append `turns` locally; explicit commitments write `facts`/`reminders` + `sync_outbox` (`local_only=0`).
2. **Idle/Nightly Trigger:** At >=10 min idle or 03:00 on AC+Wi-Fi, enqueue unconsolidated non-private turns into `sync_outbox`.
3. **Idempotent Flush:** Worker uploads `(device_id, row_id, op, idempotency_key)`; marks `synced_at` on 200 ACK.
4. **Remote Reflection:** Cloud LLM extracts episodes, entity links, and contradiction proposals tagged with `base_turn_id`.
5. **Local Authoritative Commit:** Pi applies proposals in a SQLite transaction; if a local edit touched `(entity_id, predicate)` after `base_turn_id`, **local Pi wins**.
6. **Cold Eviction:** Synced episodes >90d with low decay score prune from `memory_vec`, keeping compact local summaries.
7. **Offline Mode:** Outbox caps at 50 MB; deterministic extractors + local FTS5/`vec0` stay 100% functional.

## 4. Local Vector Stores & Embeddings on ARM64 `[verified]`

|Store (PyPI)|`linux_aarch64` Wheel|RAM / Build Cost|Pi 5 Assessment|
|:--|:--|:--|:--|
|**`sqlite-vec`** (`0.1.9`)|**Yes** (`py3-none-manylinux_2_17_aarch64`)|<1 MB bin; ~15 MB/10k x 384d `f32`; 0 build|**Pick:** NEON SIMD + ACID WAL w/ FTS5 + metadata filter (<=50k vecs).|
|**`sqlite-vss`** (`0.1.2`)|**No** (0 `linux_aarch64`)|Faiss RAM|Archived/superseded by `sqlite-vec`.|
|**`Chroma`** (`1.5.9`)|**Yes** (`manylinux_2_17_aarch64`)|~100–200 MB+ RAM|Heavy dep tree; splits DB transactions.|
|**`LanceDB`** (`0.42.1`)|**Yes** (`cp311-manylinux_2_28_aarch64`)|Low idle RAM|Overkill <50k rows; separate from FTS5.|
|**`Qdrant`** (`1.20.1`)|Pure Python (`py3-none-any`); Rust server|Local mode = **Python+NumPy JSON** `[verified]`; server ~50–100 MB|Local mode lacks ANN; server adds daemon.|
|**`FAISS`** (`1.16.1`)|**Yes** (`manylinux_2_27_aarch64`)|RAM-resident C++|No WAL, deletes, or SQL join.|
|**`hnswlib`** (`0.8.0`)|**No** (`sdist` only; needs `g++`)|Manual tombstones|Build risk on ARM64; no metadata filter.|
|**`usearch`** (`2.26.6`)|**Yes** (`manylinux_2_26_aarch64`)|`mmap` HNSW|Backup >100k vectors; no SQL transactions.|
|**`DuckDB-VSS`** (`2.0.1`)|**Yes** (`manylinux_2_26_aarch64`)|HNSW **RAM-pinned**, bypasses `memory_limit` `[published]`|OOM risk on 8 GB Pi.|
|**`numpy`** (`2.5.5`)|**Yes** (`manylinux_2_27_aarch64`)|~15 MB/10k x 384d|Lacks ACID writes/persistence.|

|Embedding Model (ONNX INT8)|Params / Dims / Tok|Size (FP32 / INT8)|Pi 5 Query Latency|Verdict|
|:--|:--|:--|:--|:--|
|**`snowflake-arctic-embed-xs`**|22M / 384d / 512|~90 / ~23 MB|~15–30 ms `[inferred]`|**Pick:** MiniLM speed, better retrieval.|
|**`all-MiniLM-L6-v2`**|22.7M / 384d / 256|~85 / ~23 MB|~15–30 ms `[inferred]`|Fallback; 256-tok truncation.|
|**`bge-small-en-v1.5`**|33.4M / 384d / 512|~133 / ~34 MB|~25–45 ms `[inferred]`|Strong runner-up (~1.4x MiniLM).|
|**`nomic-embed-text-v1.5`**|137M / 768d (MRL) / 8192|~260 MB (FP16)|`v1` 512t: ~1,380 ms INT8 / ~2,600 ms FP32 `[published]`|Too slow for CPU hot path.|
|**`google/embeddinggemma-300m`**|308M / 768d (MRL) / 2048|~330–400 MB (Q4/Q8; no FP16)|>150–400 ms `[inferred]`|RAM/latency overkill on Pi 5.|

## 5. Forgetting, Consolidation & Privacy `[published]` / `[inferred]`

* **Decay Score:** $\text{score}(m) = 0.50\,\text{rel} + 0.25\,\exp(-\Delta t_{\text{days}}/30)\cdot\min(1, 0.5+0.15\ln(1+\text{access\_count})) + 0.25\,\text{imp}$. Core facts (`importance >= 0.85`) and pending `reminders` never decay.
* **Dedup:** Cosine distance `<= 0.08` on same `(subject_entity_id, predicate)` increments `access_count` and refreshes `last_accessed_at` instead of duplicating.
* **Contradictions:** Single-valued predicates (`works_at`, `lives_in`) set `valid_to = new.valid_from`, `superseded_by = new.id`, `memory_index.is_active = 0`, and rewrite content to `"<Entity> formerly <pred> <old_val> (until YYYY-MM-DD)"`.
* **Entity-Preserving Summary:** Prompts forbid pronoun collapse (`he`/`she`/`they`), locking `[ISO-Date] <CanonicalName#id> <verb> <object> [location]`.
* **Privacy (`local_only = 1`):** Face/voiceprint vectors, raw audio, health facts, PINs, and `"keep private"` turns stay `local_only = 1`, excluded from `sync_outbox`.

## 6. Local SQLite Schema & Validation Tests `[verified]`

```sql
PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA synchronous=NORMAL;

CREATE TABLE IF NOT EXISTS entities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL CHECK (kind IN ('person','place','org','device','thing')),
    canonical_name TEXT NOT NULL,
    disambiguator TEXT NOT NULL DEFAULT '',
    speaker_id TEXT UNIQUE,
    face_id TEXT UNIQUE,
    relationship TEXT NOT NULL DEFAULT 'acquaintance',
    affinity_score REAL NOT NULL DEFAULT 0.0,
    first_seen_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
    last_seen_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
    local_only INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_entities_name ON entities(canonical_name COLLATE NOCASE);

CREATE TABLE IF NOT EXISTS entity_aliases (
    alias TEXT NOT NULL COLLATE NOCASE,
    entity_id INTEGER NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    PRIMARY KEY (alias, entity_id)
);

CREATE TABLE IF NOT EXISTS turns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    speaker_entity_id INTEGER REFERENCES entities(id) ON DELETE SET NULL,
    role TEXT NOT NULL CHECK (role IN ('user','assistant','system','tool')),
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
    consolidated INTEGER NOT NULL DEFAULT 0,
    local_only INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_turns_unconsolidated ON turns(consolidated, id) WHERE consolidated = 0;

CREATE TABLE IF NOT EXISTS episodes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    summary TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    location TEXT NOT NULL DEFAULT '',
    participants_json TEXT NOT NULL DEFAULT '[]',
    importance REAL NOT NULL DEFAULT 0.5,
    valence REAL NOT NULL DEFAULT 0.0,
    last_accessed_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
    access_count INTEGER NOT NULL DEFAULT 1,
    local_only INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_episodes_time ON episodes(occurred_at DESC);

CREATE TABLE IF NOT EXISTS facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_entity_id INTEGER NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    predicate TEXT NOT NULL,
    object_text TEXT NOT NULL,
    object_entity_id INTEGER REFERENCES entities(id) ON DELETE SET NULL,
    fact_type TEXT NOT NULL DEFAULT 'semantic' CHECK (fact_type IN ('semantic','procedural','affective')),
    confidence REAL NOT NULL DEFAULT 0.9,
    importance REAL NOT NULL DEFAULT 0.5,
    valid_from TEXT NOT NULL,
    valid_to TEXT,
    recorded_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
    superseded_by INTEGER REFERENCES facts(id) ON DELETE SET NULL,
    source_episode_id INTEGER REFERENCES episodes(id) ON DELETE SET NULL,
    last_accessed_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
    access_count INTEGER NOT NULL DEFAULT 1,
    local_only INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_facts_active ON facts(subject_entity_id, predicate) WHERE valid_to IS NULL;
CREATE INDEX IF NOT EXISTS idx_facts_obj ON facts(object_entity_id) WHERE valid_to IS NULL;

CREATE TABLE IF NOT EXISTS reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id INTEGER REFERENCES entities(id) ON DELETE SET NULL,
    title TEXT NOT NULL,
    trigger_type TEXT NOT NULL CHECK (trigger_type IN ('time','event','person_seen')),
    trigger_at TEXT,
    trigger_cue TEXT NOT NULL DEFAULT '',
    recurrence_cron TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','fired','completed','cancelled')),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
    fired_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_reminders_pending ON reminders(status, trigger_type, trigger_at) WHERE status = 'pending';

CREATE TABLE IF NOT EXISTS memory_index (
    doc_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_table TEXT NOT NULL CHECK (source_table IN ('facts','episodes')),
    source_id INTEGER NOT NULL,
    entity_id INTEGER REFERENCES entities(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
    UNIQUE(source_table, source_id)
);

CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(content, content='memory_index', content_rowid='doc_id', tokenize='porter unicode61');
CREATE VIRTUAL TABLE IF NOT EXISTS memory_vec USING vec0(doc_id INTEGER PRIMARY KEY, is_active INTEGER, embedding float[384] distance_metric=cosine);

CREATE TRIGGER IF NOT EXISTS trg_mem_ai AFTER INSERT ON memory_index BEGIN
    INSERT INTO memory_fts(rowid, content) VALUES (new.doc_id, new.content);
END;
CREATE TRIGGER IF NOT EXISTS trg_mem_au AFTER UPDATE ON memory_index BEGIN
    INSERT INTO memory_fts(memory_fts, rowid, content) VALUES ('delete', old.doc_id, old.content);
    INSERT INTO memory_fts(rowid, content) VALUES (new.doc_id, new.content);
    UPDATE memory_vec SET is_active = new.is_active WHERE doc_id = new.doc_id;
END;
CREATE TRIGGER IF NOT EXISTS trg_mem_ad AFTER DELETE ON memory_index BEGIN
    INSERT INTO memory_fts(memory_fts, rowid, content) VALUES ('delete', old.doc_id, old.content);
    DELETE FROM memory_vec WHERE doc_id = old.doc_id;
END;
CREATE TRIGGER IF NOT EXISTS trg_fact_ad AFTER DELETE ON facts BEGIN
    DELETE FROM memory_index WHERE source_table = 'facts' AND source_id = old.id;
END;
CREATE TRIGGER IF NOT EXISTS trg_episode_ad AFTER DELETE ON episodes BEGIN
    DELETE FROM memory_index WHERE source_table = 'episodes' AND source_id = old.id;
END;

CREATE TABLE IF NOT EXISTS sync_outbox (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name TEXT NOT NULL,
    row_id INTEGER NOT NULL,
    op TEXT NOT NULL CHECK (op IN ('upsert','delete')),
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
    synced_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_outbox_unsent ON sync_outbox(synced_at) WHERE synced_at IS NULL;
```

**Test Results (SQLite 3.54.0 + `sqlite-vec` 0.1.9, WAL temp DB, 384-dim vectors):**

|Test|What Broke|Verified Fix & Outcome|
|:--|:--|:--|
|**1. Job Change**|`vec0` `k=1` + `JOIN` `WHERE m.is_active=1` returned **`0` rows**: ANN ran before `JOIN` picked inactive `Acme Robotics`.|Inline `vec0` column `is_active` + `trg_mem_au` returned `SpaceX` at `k=1`; `2025-06-01` point-in-time SQL returned `Acme Robotics`.|
|**2. Same Name (ER)**|`canonical_name='Alex'` or alias `'Al'` returned **2 colliding rows**; `UNIQUE(name)` blocks the second person.|Non-unique `canonical_name` + `disambiguator` + `entity_aliases` + `speaker_id`/`face_id`; `'spk_alex_2'` resolved neighbor deterministically.|
|**3. Reminder Restart**|Cold Pi boots without RTC coin cell reset clock before NTP, risking missed/premature `time` triggers.|WAL reopen kept `time` and `person_seen` reminders and caught overdue `17:00` at `17:30`; scheduler gates `time` on `clock_synced()`.|
|**4. FTS5+`vec0` Delete & Syntax**|Direct `DELETE FROM facts` orphaned indexes; reopening DB without `PRAGMA foreign_keys=ON` (connection-scoped!) silently broke `entities` cascades (`[(4,)]` remained); raw speech (`"What's Alex's dog?"`, `"TARS-OS memory"`) crashed `FTS5 MATCH`.|Setting `PRAGMA foreign_keys=ON` per connection + `trg_fact_ad`/`trg_episode_ad` -> `trg_mem_ad` cleared `memory_index`/`fts`/`vec0` (`[]`) on fact & entity deletes; `fts5_sanitize()` cleared syntax.|

## 7. Real-Time Recall Path & `<50 ms` Budget `[inferred]`

```python
def recall(db, embedder, utterance: str, speaker_id: str | None, token_budget: int = 600) -> str:
    q_vec = pack_f32(embedder.encode_int8(utterance))  # overlap w/ ASR tail if streaming
    spk = db.one("SELECT id, canonical_name, relationship, affinity_score FROM entities WHERE speaker_id=?", speaker_id)
    due = db.all("SELECT title, trigger_at FROM reminders WHERE status='pending' AND ((trigger_type='time' AND trigger_at<=?) OR entity_id=?)", now_iso(), spk.id if spk else -1)
    fts = db.all("SELECT rowid AS doc_id, bm25(memory_fts) AS r FROM memory_fts JOIN memory_index m ON m.doc_id=rowid WHERE memory_fts MATCH ? AND m.is_active=1 ORDER BY r LIMIT 20", fts5_sanitize(utterance))
    vec = db.all("SELECT doc_id, distance FROM memory_vec WHERE embedding MATCH ? AND k=20 AND is_active=1 ORDER BY distance", q_vec)
    hop = db.all("SELECT s.canonical_name, f.predicate, f.object_text FROM facts f JOIN entities s ON s.id=f.subject_entity_id WHERE f.valid_to IS NULL AND (f.subject_entity_id=? OR f.object_entity_id=?) LIMIT 12", spk.id, spk.id)
    scores = {}
    for rank, r in enumerate(fts, 1): scores[r.doc_id] = scores.get(r.doc_id, 0) + 1.0 / (60 + rank)
    for rank, r in enumerate(vec, 1): scores[r.doc_id] = scores.get(r.doc_id, 0) + 1.0 / (60 + rank)
    return format_budgeted_block(spk, due, hop, hydrate_and_rerank_recency(db, scores, limit=12), token_budget)
```

|Stage|Estimated Pi 5 Latency `[inferred]`|Notes|
|:--|:--|:--|
|ONNX INT8 embed (`arctic-embed-xs`, ~15 tok)|15–25 ms (0 ms prefetched)|Overlap on ASR finalization.|
|`memory_vec` ANN (`k=20`, `is_active=1`, <=25k rows)|6–12 ms|`sqlite-vec` NEON SIMD.|
|`memory_fts` BM25 + speaker/reminders/1-hop SQL|2–4 ms|WAL snapshot + `mmap_size=64MB`.|
|RRF + recency merge + token pack (`<=600` tok)|1–2 ms|Pure Python dict merge.|
|**Total**|**~24–43 ms** (**~9–18 ms** prefetched)|Fits `<50 ms` voice target.|

## 8. Do-Not-Build List `[verified]` / `[inferred]`

1. **Per-turn GraphRAG/LightRAG LLM extraction on Pi:** Adds multi-second latency and CPU/token burn; consolidate asynchronously.
2. **JVM, Neo4j, Postgres, or Redis daemons on Pi:** Reserve 8 GB RAM for STT/TTS/vision.
3. **PyTorch `sentence-transformers` or `FlashRank` reranking per turn:** Use ONNX Runtime INT8 + RRF instead.
4. **Separate vector index (`hnswlib`, `FAISS`, `Chroma`, `DuckDB-VSS`) beside SQLite:** Causes split-brain deletes or OOMs.
5. **Autonomous multi-turn memory-edit loops in live speech:** Record turns deterministically; distill offline/idle.
6. **Bidirectional CRDT multi-master sync:** Single-authority local SQLite + `sync_outbox` prevents conflicts.

## Key Sources
[CoALA](https://arxiv.org/abs/2309.02427) · [MemGPT](https://arxiv.org/abs/2310.08560) · [Sleep-time Compute](https://arxiv.org/abs/2504.13171) · [Generative Agents](https://arxiv.org/abs/2304.03442) · [ACT-R](https://act-r.psy.cmu.edu/) · [Soar](https://soar.eecs.umich.edu/) · [Mem0](https://github.com/mem0ai/mem0) · [Graphiti](https://github.com/getzep/graphiti) · [Letta](https://github.com/letta-ai/letta) · [Cognee](https://github.com/topoteretes/cognee) · [Supermemory](https://github.com/supermemoryai/supermemory) · [Memobase](https://github.com/memodb-io/memobase) · [MemOS](https://github.com/MemTensor/MemOS) · [LangMem](https://github.com/langchain-ai/langmem) · [LlamaIndex](https://github.com/run-llama/llama_index) · [txtai](https://github.com/neuml/txtai) · [Morphik](https://github.com/morphik-org/morphik-core) · [MemoryOS](https://github.com/BAI-LAB/MemoryOS) · [A-MEM](https://github.com/agiresearch/A-mem) · [HippoRAG](https://github.com/OSU-NLP-Group/HippoRAG) · [GraphRAG](https://github.com/microsoft/graphrag) · [LightRAG](https://github.com/HKUDS/LightRAG) · [Basic Memory](https://github.com/basicmachines-co/basic-memory) · [Redis AMS](https://github.com/redis/agent-memory-server) · [sqlite-vec](https://github.com/asg017/sqlite-vec) · [DuckDB VSS](https://duckdb.org/docs/extensions/vss) · [Arctic-XS](https://huggingface.co/Snowflake/snowflake-arctic-embed-xs) · [BGE-Small](https://huggingface.co/BAAI/bge-small-en-v1.5) · [EmbeddingGemma](https://huggingface.co/google/embeddinggemma-300m) · [Nomic-v1.5](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5) · [PowerSync](https://www.powersync.com/)
