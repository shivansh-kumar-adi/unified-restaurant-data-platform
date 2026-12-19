# Unified Restaurant Data Platform

**End-to-End Data Engineering, Analytics & AI Systems**

Dual-target (**DuckDB local/CI** and **AWS S3 + Snowflake cloud**) lakehouse, dimensional warehouse, and hybrid AI copilot platform built with contract-enforced ingestion, Medallion modeling, Write–Audit–Publish (WAP) quality gating, ChromaDB retrieval, and SQLGlot AST-validated Text-to-SQL.

> **Disclaimer:** Independent personal engineering project by **Shivansh Kumar**. This project is **not** an official Zomato product and has no affiliation with Zomato. Reference restaurant metadata originates from public third-party educational Kaggle uploads; all customer, menu, order, order-item, payment, and delivery-event operational records are **synthetically generated** (`data_origin = 'synthetic'`). Local execution runs on **DuckDB + ChromaDB** at **$0** cloud or API cost.

---

## 1. Introduction

Operational food-delivery analytics systems often break down between data engineering and AI serving: schema drift silently corrupts downstream aggregates, Snowflake `COPY INTO` load history expires after 64 days, unverified tables reach BI dashboards before tests run, and naive LLM-to-SQL integrations expose databases to destructive statements or prompt injection.

The **Unified Restaurant Data Platform** addresses these failure modes with a cohesive, observable architecture spanning raw ingestion, a four-zone Parquet lake, dbt Medallion + SCD Type 2 modeling, WAP promotion, Airflow orchestration, incremental AI enrichment, grounded RAG, AST-enforced Text-to-SQL, FastAPI serving, and a four-workspace Streamlit dashboard.

---

## 2. Key Engineering Capabilities

- **Contract-Validated 8-Domain Ingestion:** Pandera schema validation, PII redaction/salted hashing (`password` stripped on `customers`), SHA-256 manifest deduplication, and dead-letter quarantine routing.
- **Four-Zone Snappy Parquet Lake:** Strict separation of `raw/`, `validated/`, `quarantine/`, and `curated/` zones across local storage or AWS S3.
- **Dual-Target Warehouse & Permanent Idempotency:** Runs locally on DuckDB (`$0`) with AWS S3 + Snowflake parity, backed by `meta.file_load_manifest` to close Snowflake's 64-day `COPY INTO` deduplication gap.
- **Medallion + SCD Type 2 + WAP:** Bronze → Silver (SCD2 history) → `marts_staging` (112 dbt nodes) → atomic promotion to 17 Gold `marts`.
- **Incremental AI & Grounded RAG:** `NOT EXISTS` incremental review enrichment with SimHash near-duplicate detection, ChromaDB Maximal Marginal Relevance (MMR) retrieval, `<review_context>` XML sandboxing, and `[doc_id]` citations.
- **AST-Validated Text-to-SQL:** Recursive SQLGlot AST inspection enforcing single-statement `SELECT`-only queries, Gold-layer table allowlisting, automatic `LIMIT` bounds, read-only connections, and `meta.sql_audit_log` telemetry.
- **Hybrid Query Routing & FastAPI Serving:** Classifies analytical, qualitative, and combined queries; serves 9 REST endpoints with Bearer/`X-API-Key` auth, `GZip` compression, and lazy AI router initialization.

---

## 3. Technology Stack

| Category | Technologies |
|---|---|
| **Ingestion & Data Contracts** | Python 3.11, Pandera, PyArrow / Snappy Parquet |
| **Data Lake & Warehouse** | Local Filesystem / AWS S3, DuckDB (local/CI), Snowflake (cloud target) |
| **Modeling & Data Quality** | dbt (`dbt-core`, `dbt-duckdb`), SCD Type 2, Write–Audit–Publish (WAP) |
| **Orchestration** | Apache Airflow 3.0.x (6 modular DAGs) |
| **AI, Vector Search & Security** | ChromaDB (MMR), OpenAI API (optional) + deterministic `$0` local fallback, SQLGlot AST, SimHash |
| **Backend API & Dashboard** | FastAPI, Uvicorn, Pydantic v2, HTTPX, Streamlit, Plotly (`carto-positron` map) |
| **Testing, Linting & CI/CD** | pytest, Ruff, mypy, Docker Compose, GitHub Actions |

---

## 4. System Architecture

![System Architecture](architecture/system-architecture.png)

*Additional architecture views:* [architecture/system-architecture.svg](architecture/system-architecture.svg) · [architecture/data-flow.png](architecture/data-flow.png)

The platform enforces a unidirectional flow from 8 raw operational domains into a four-zone data lake, Medallion warehouse layers, and WAP-gated Gold marts before serving BI and AI consumers, with **Governance & Quality**, **Security & Privacy**, and **Observability & FinOps** operating as cross-cutting layers. For full details, see [docs/architecture.md](docs/architecture.md).

---

## 5. Data Engineering Pipeline

![Data Flow](architecture/data-flow.png)

The ingestion pipeline processes **8 domains**: `restaurants`, `menus`, `reviews`, `customers`, `orders`, `order_items`, `payments`, and `delivery_events`.

- **Validation & Quarantine:** Every batch is checked against Pandera contracts. Invalid rows are isolated into `quarantine/` with structured error metadata rather than failing the entire batch.
- **PII Scrubbing:** Passwords are dropped at ingestion; identity/contact tokens are redacted or salted using `PII_HASH_SALT`.
- **Audited Batch Metrics:** **10,813** raw records processed → **10,786** valid loaded, **22** quarantined, **5** duplicate records dropped, and **75** PII tokens redacted.

See [docs/data-engineering.md](docs/data-engineering.md) and [examples/sample-data-contract.yaml](examples/sample-data-contract.yaml).

---

## 6. Data Lake and Warehouse Design

- **Four-Zone Data Lake:** `raw/` (immutable landing + SHA-256 fingerprint) → `validated/` (contract-checked, PII-scrubbed) → `quarantine/` (dead-letter Parquet) → `curated/` (partitioned Snappy Parquet; **47 Parquet files** in the audited lake).
- **Dual-Target Warehouse:** Uses **DuckDB** (`data/zomato_local.duckdb`) for `$0` local/CI execution while maintaining DDL and role parity (`ROLE_INGEST`, `ROLE_TRANSFORM`, `ROLE_AI_READONLY`) for **Snowflake + AWS S3**.
- **Permanent Load Idempotency:** `meta.file_load_manifest` permanently records ingested file SHA-256 digests so files are never double-loaded even beyond Snowflake's 64-day `COPY INTO` metadata retention window.

See [docs/data-warehouse.md](docs/data-warehouse.md).

---

## 7. dbt Transformations and Data Modeling

The dbt layer transforms Bronze tables into a dimensional star schema and pre-computed analytical marts:

- **Bronze:** Raw typed warehouse ingestion.
- **Silver & SCD Type 2:** Deduplicated entities and `dim_restaurants` SCD Type 2 snapshots (`is_current`, `valid_from`, `valid_to`), verified at **0** duplicate `is_current = true` IDs.
- **Marts Staging (`marts_staging`) → Gold (`marts`):** **112 dbt nodes** execute and pass tests in `marts_staging` before atomic WAP promotion to **17 Gold tables** (`fct_orders`, `dim_restaurants`, `mart_daily_city_revenue`, `mart_restaurant_performance`, `mart_review_insights`, `mart_delivery_sla`, and supporting marts).

See [examples/sample-dbt-model.sql](examples/sample-dbt-model.sql).

---

## 8. Airflow Orchestration and Reliability

Six modular **Airflow 3.0.x** DAGs (`01_ingest_validate_lake` through `06_observability_and_cost`) coordinate ingestion, warehouse loading, dbt WAP promotion, AI enrichment, ChromaDB vector sync, and observability/cost telemetry. Each DAG configures retries, exponential backoff, execution timeouts, and failure alert webhooks.

See [examples/sample-airflow-workflow.py](examples/sample-airflow-workflow.py).

---

## 9. AI and Review Intelligence

- **Incremental Enrichment:** Queries unenriched records via `NOT EXISTS` against `ai.review_enriched` so previously enriched reviews are skipped (**246 reviews enriched**).
- **Structured Extraction & Dedup:** Extracts sentiment labels, complaint categories, and **SimHash** near-duplicate fingerprints after PII scrubbing.
- **Cost-Controlled Dual Inference:** Supports OpenAI structured outputs (`gpt-4o-mini`) when `OPENAI_API_KEY` is configured and falls back deterministically to a local **`$0`** inference path otherwise. Token counts and USD spend are logged to `meta.ai_cost_log` under `OPENAI_MAX_COST_PER_RUN_USD` and `OPENAI_MONTHLY_BUDGET_USD=5.00`.

See [docs/ai-and-rag.md](docs/ai-and-rag.md).

---

## 10. RAG Architecture

- **Vector Store:** **246 enriched reviews** indexed in **ChromaDB** with metadata filters (`city`, `sentiment_label`, `complaint_category`, `data_origin`).
- **Retrieval & Grounding:** Uses **Maximal Marginal Relevance (MMR)** for diverse evidence selection, wraps retrieved excerpts inside `<review_context>` XML delimiters to isolate untrusted review text from system instructions, and requires `[doc_id]` source citations.
- **Hybrid Query Router:** Routes user questions across **Analytical** (SQL), **Qualitative** (RAG), and **Combined** (SQL + RAG synthesis) execution paths (**91.7%** router accuracy in offline evals).

---

## 11. Secure Text-to-SQL Implementation

All LLM- or fallback-generated SQL passes through a deterministic **SQLGlot AST** gate before execution:

1. **Single-Statement `SELECT` Only:** Rejects DDL, DML (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`), `PRAGMA`, `COPY`, `ATTACH`, and multi-statement payloads.
2. **Recursive Table Allowlisting:** Inspects CTEs, subqueries, and joins against `config/allowed_sql_tables.yaml` (Gold `marts` only; Bronze, Silver, and `meta.*` tables are blocked).
3. **Query Bounds & Read-Only Connection:** Enforces row `LIMIT` bounds and executes on a read-only DuckDB connection.
4. **Full Auditability:** Logs allowed and blocked attempts to `meta.sql_audit_log` (**100.0%** unsafe SQL block rate).

See [docs/text-to-sql-security.md](docs/text-to-sql-security.md).

---

## 12. FastAPI Backend

The REST API exposes 9 endpoints (`/health`, `/ready`, `/api/v1/kpis/overview`, `/api/v1/restaurants/top`, `/api/v1/reviews/insights`, `/api/v1/governance/quality`, `/api/v1/analytics/command-centre`, `/api/v1/analytics/city-intelligence`, `/api/v1/chat/query`).

- **Security:** Constant-time `hmac.compare_digest` Bearer / `X-API-Key` authentication, strict Pydantic v2 input caps (`<= 500` chars), Request-ID correlation headers, and sanitized error handlers.
- **Startup & Transport Optimization:** Lazy-imports the Hybrid AI router inside `/api/v1/chat/query` (deferring `chromadb` from server startup) and applies `GZipMiddleware(minimum_size=1024)`.

See [examples/sample-api-request.json](examples/sample-api-request.json).

---

## 13. Streamlit Analytics Dashboard

The frontend delivers four focused workspaces backed by `@st.cache_data` (30s TTL for analytics, 10s for `/health`, scoped by auth token digest) and `@st.fragment` isolation to prevent full-script reruns on interactive controls.

## Dashboard Preview

### Command Centre
![Command Centre](screenshots/command-centre.png)
*Dark obsidian enterprise telemetry displaying executive KPIs, dual-axis Order & GMV velocity (non-negative order axis), Payment Rails donut breakdown, Day × Hour demand matrix, and Pipeline Events.*

### City Intelligence
![City Intelligence](screenshots/city-intelligence.png)
*Light `carto-positron` spatial workspace with blue delivery/revenue/SLA overlays, weekday and hourly delivery-time distributions, and locality-level hotspot aggregation.*

### AI & Review Intelligence
![AI & Review Intelligence](screenshots/ai-review-intelligence.png)
*Hybrid AI Copilot executing an analytical query (`Path: ANALYTICAL`, `179 ms`, `$0.000000`) with an AST-validated SQL preview, full-width Gold-mart results, and review sentiment/complaint breakdowns.*

### Platform Observability
![Platform Observability](screenshots/platform-observability.png)
*Operational governance console tracking the composite DQ score (`99.93 / 100`, `112/112` dbt nodes), pipeline run history, AI token/cost telemetry, and the Text-to-SQL security audit trail.*

---

## 14. Governance, Security and Observability

- **Write–Audit–Publish (WAP):** Gold tables are built in `marts_staging`, audited by 112 dbt tests and cross-layer reconciliation checks, and atomically promoted to `marts` (**99.93/100** DQ score).
- **Honest Data Freshness:** The top telemetry bar explicitly separates **Latest Data Date**, **Last Successful Run**, and **Refreshed** timestamps so historical batch data is never presented as real-time streaming.

See [docs/governance-and-quality.md](docs/governance-and-quality.md).

---

## 15. Performance Engineering and Verified Benchmarks

Measured on local Windows (`127.0.0.1`, DuckDB + ChromaDB) at frozen commit `edf6ffb`:

| Metric | Before Optimization | After Optimization (`edf6ffb`) | Impact |
|---|---|---|---|
| FastAPI cold import (`src.api.main`) | `4,793.60 ms` | **`819.95 ms`** | **5.85× faster** (`chromadb` deferred) |
| Uvicorn cold boot (to `/health` `200`) | `2,266.90 ms` | **`1,046.09 ms`** | **2.17× faster** |
| `/api/v1/analytics/city-intelligence` wire size | `37,224 B` | **`5,636 B`** (`gzip`) | **84.9% smaller** |
| `/api/v1/reviews/insights` wire size | `7,727 B` | **`986 B`** (`gzip`) | **87.2% smaller** |
| `/api/v1/analytics/command-centre` wire size | `6,597 B` | **`1,006 B`** (`gzip`) | **84.8% smaller** |
| Streamlit `AppTest` Command Centre warm rerun | `212.54 ms` | **`100.27 ms`** | **2.12× faster** |
| Streamlit `AppTest` AI sample query select | `149.37 ms` | **`91.47 ms`** | **1.63× faster** |

**Idle Warm API P50 Latencies:** `/health` (`24.54 ms`), `/api/v1/kpis/overview` (`26.71 ms`), `/api/v1/analytics/command-centre` (`28.72 ms`), `/api/v1/analytics/city-intelligence` (`32.51 ms`), `/api/v1/reviews/insights` (`23.82 ms`), `/api/v1/governance/quality` (`24.37 ms`), `/api/v1/restaurants/top?limit=12` (`25.03 ms`), `/api/v1/chat/query` (`161.75 ms` warm P50 after `1,085.19 ms` first lazy-import call).

See [docs/performance.md](docs/performance.md).

---

## 16. Testing and Evaluation Results

| Check / Suite | Result |
|---|---|
| Full `pytest` suite (`tests/unit`, `tests/security`, `tests/integration`) | **50 passed** |
| Isolated `unit` + `security` `pytest` run | **47 passed** |
| `ruff check` & `ruff format --check` | **Passed** (`44` files formatted) |
| `mypy src` | **Passed** (`33` source files, `0` issues) |
| `py_compile` (`frontend/styles.py`, `frontend/app.py`) | **Passed** |
| Offline Eval — Hybrid Router Accuracy | **91.7%** |
| Offline Eval — Enrichment Sentiment Accuracy | **83.3%** |
| Offline Eval — Enrichment Complaint Classification | **100.0%** |
| Offline Eval — Unsafe SQL Block Rate | **100.0%** |

See [docs/testing-and-evaluation.md](docs/testing-and-evaluation.md) and [metrics/verified-results.md](metrics/verified-results.md).

---

## 17. Local Setup Overview

This public showcase repository omits the private application source code (`src/`, `frontend/`, `airflow/`, `dbt_zomato/`). In the full private codebase, the entire stack executes locally at **$0** cost via:
1. `python -m src.warehouse.local_pipeline_runner --days 5 --restaurants 120 --customers 600 --orders-per-day 180`
2. Incremental review enrichment + ChromaDB embedding sync (`ai.review_enriched` + `chroma_data/`)
3. `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` and `streamlit run frontend/app.py`

See [docs/local-setup-overview.md](docs/local-setup-overview.md).

---

## 18. Project Limitations and Honest Engineering Notes

- **Browser-Level Timing Unmeasured:** Headless Chromium CDP performance profiling timed out before initial DOM selectors mounted; server-side Streamlit `AppTest` and FastAPI benchmarks are verified, while client-side DOM rendering and live `carto-positron` map-tile timings remain unmeasured.
- **Synthetic Demo Scale:** Local benchmarks reflect single-node DuckDB + ChromaDB demo volumes (`990` orders, `120` active restaurants, `246` reviews) rather than multi-terabyte cloud production clusters.
- **Cloud & Live LLM Targets:** Snowflake, AWS S3, and OpenAI paths are implemented and unit-tested; end-to-end verification ran on the local `$0` deterministic stack.

See [docs/limitations.md](docs/limitations.md).

---

## 19. Author Information

- **Author:** Shivansh Kumar
- **Personal Website:** [https://shivanshonline.in](https://shivanshonline.in)
- **Portfolio:** [https://portfolio.shivanshonline.in](https://portfolio.shivanshonline.in)
- **LinkedIn:** [https://www.linkedin.com/in/shivansh-kumar-adi](https://www.linkedin.com/in/shivansh-kumar-adi)
- **GitHub:** [https://github.com/shivansh-kumar-adi/unified-restaurant-data-platform](https://github.com/shivansh-kumar-adi/unified-restaurant-data-platform)
