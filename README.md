# Unified Restaurant Data Platform

**An end-to-end data engineering, analytics and AI platform for restaurant and food-delivery data.**

It ingests 8 operational data domains with schema contracts, models them into a dimensional warehouse (dbt, Medallion layers, SCD Type 2), gates every release with Write–Audit–Publish, and serves the result through a FastAPI backend, a Streamlit dashboard, and a hybrid AI copilot (RAG + safe Text-to-SQL).

It runs locally at **$0** on DuckDB + ChromaDB, and is **deployed and tested on AWS** (EC2, S3, IAM, CloudWatch, ECR) with Snowflake as the warehouse target.

> **Disclaimer:** Independent personal project by **Shivansh Kumar**. It is **not** an official Zomato product and has no affiliation with Zomato. Reference restaurant metadata comes from public third-party educational Kaggle uploads. All customer, menu, order, order-item, payment and delivery-event records are **synthetically generated** (`data_origin = 'synthetic'`).

### Highlights

| | |
|---|---|
| **8** data domains ingested with Pandera contracts | **112** dbt nodes passing before every Gold promotion |
| **17** Gold marts, promoted atomically via WAP | **99.93 / 100** composite data-quality score |
| **100%** unsafe SQL blocked (AST-validated Text-to-SQL) | **5.85×** faster API cold import after lazy loading |
| **$0** to run locally (DuckDB + ChromaDB) | **Deployed on AWS:** EC2 + Docker, S3 lake, IAM, CloudWatch, ECR |

---

## 1. Introduction

Food-delivery analytics tends to break in the gap between data engineering and AI serving:

- schema drift silently corrupts downstream aggregates;
- Snowflake `COPY INTO` load history expires after 64 days, so old files can be loaded twice;
- unverified tables reach dashboards before tests have run;
- naive LLM-to-SQL integrations can run destructive statements or fall to prompt injection.

This project addresses each of these: contract-validated ingestion, a four-zone Parquet lake, dbt Medallion + SCD Type 2 modeling, WAP promotion, Airflow orchestration, incremental AI enrichment, grounded RAG, AST-checked Text-to-SQL, a FastAPI backend and a four-workspace Streamlit dashboard.

---

## 2. Key Features

- **Contract-validated ingestion (8 domains):** Pandera schemas, PII redaction and salted hashing (`password` is dropped on `customers`), SHA-256 manifest deduplication, and dead-letter quarantine for bad rows.
- **Four-zone Parquet lake:** `raw/`, `validated/`, `quarantine/`, `curated/` on local disk or AWS S3 (Snappy Parquet).
- **Dual-target warehouse:** DuckDB locally and in CI, Snowflake in the cloud. `meta.file_load_manifest` records file digests permanently, which closes Snowflake's 64-day `COPY INTO` deduplication gap.
- **Medallion + SCD Type 2 + WAP:** Bronze → Silver (SCD2 history) → `marts_staging` → atomic promotion to 17 Gold marts.
- **Incremental AI enrichment and grounded RAG:** `NOT EXISTS`-based incremental enrichment, SimHash near-duplicate detection, ChromaDB retrieval with MMR, `<review_context>` XML sandboxing and `[doc_id]` citations.
- **AST-validated Text-to-SQL:** SQLGlot inspection allows only single-statement `SELECT` on allowlisted Gold tables, with automatic `LIMIT`, read-only connections and full audit logging.
- **Hybrid query routing and API:** questions are routed to SQL, RAG or both. FastAPI serves 9 endpoints with Bearer / `X-API-Key` auth and GZip.
- **Deployed on AWS:** S3 for the Parquet lake, EC2 + Docker for the application, IAM for least-privilege access, CloudWatch for logs and monitoring, and ECR for Docker images (see [6.1](#61-aws-cloud-architecture)).

---

## 3. Technology Stack

| Category | Technologies |
|---|---|
| **Ingestion & data contracts** | Python 3.11, Pandera, PyArrow / Snappy Parquet |
| **Data lake & warehouse** | Local filesystem / AWS S3, DuckDB (local/CI), Snowflake (cloud target) |
| **Cloud (AWS)** | EC2, S3, IAM, CloudWatch, ECR |
| **Modeling & data quality** | dbt (`dbt-core`, `dbt-duckdb`), SCD Type 2, Write–Audit–Publish |
| **Orchestration** | Apache Airflow 3.0.x (6 DAGs) |
| **AI, vector search & security** | ChromaDB (MMR), OpenAI API (optional) with a deterministic $0 local fallback, SQLGlot, SimHash |
| **Backend & dashboard** | FastAPI, Uvicorn, Pydantic v2, HTTPX, Streamlit, Plotly (`carto-positron` map) |
| **Testing & CI/CD** | pytest, Ruff, mypy, Docker Compose, GitHub Actions |

---

## 4. System Architecture

![System Architecture](architecture/system-architecture.png)

*Other views:* [system-architecture.svg](architecture/system-architecture.svg) · [data-flow.png](architecture/data-flow.png)

Data flows one way: 8 raw domains → four-zone lake → Medallion warehouse layers → WAP-gated Gold marts → BI and AI consumers. Three concerns cut across every layer: **Governance & Quality**, **Security & Privacy**, and **Observability & FinOps**. Details are in [docs/architecture.md](docs/architecture.md).

---

## 5. Data Engineering Pipeline

![Data Flow](architecture/data-flow.png)

The ingestion pipeline handles 8 domains: `restaurants`, `menus`, `reviews`, `customers`, `orders`, `order_items`, `payments` and `delivery_events`.

- **Validation and quarantine:** each batch is checked against Pandera contracts. Invalid rows go to `quarantine/` with structured error metadata, so one bad row never fails the whole batch.
- **PII handling:** passwords are dropped at ingestion; identity and contact tokens are redacted or hashed with `PII_HASH_SALT`.
- **Audited batch:** 10,813 raw records → 10,786 loaded, 22 quarantined, 5 duplicates dropped. 75 PII tokens were redacted along the way.

Related: [docs/data-engineering.md](docs/data-engineering.md), [examples/sample-data-contract.yaml](examples/sample-data-contract.yaml).

---

## 6. Data Lake and Warehouse Design

- **Lake zones:** `raw/` (immutable landing, SHA-256 fingerprint) → `validated/` (contract-checked, PII-scrubbed) → `quarantine/` (dead-letter Parquet) → `curated/` (date-partitioned Snappy Parquet, 47 files in the audited lake).
- **Warehouse targets:** DuckDB (`data/zomato_local.duckdb`) for local and CI runs, with matching DDL and roles (`ROLE_INGEST`, `ROLE_TRANSFORM`, `ROLE_AI_READONLY`) for Snowflake + S3.
- **Load idempotency:** `meta.file_load_manifest` stores the SHA-256 of every ingested file, so a file is never loaded twice, even after Snowflake's 64-day `COPY INTO` history expires.

Related: [docs/data-warehouse.md](docs/data-warehouse.md).

### 6.1 AWS Cloud Architecture

The same code that runs locally is deployed and tested on AWS using five services:

![AWS Architecture](architecture/aws-architecture.png)

*Source: [aws-architecture.png](architecture/aws-architecture.png)*

| AWS service | Purpose |
|---|---|
| **EC2** | Hosts the application and Docker services (FastAPI, Streamlit, Airflow) |
| **S3** | Cloud data lake and Parquet storage (`raw/`, `validated/`, `quarantine/`, `curated/`) |
| **IAM** | Secure, least-privilege permissions for services and roles |
| **CloudWatch** | Logs and monitoring |
| **ECR** | Stores Docker images |

How they fit together:

- **Storage:** the four lake zones map to S3 prefixes, and Snowflake loads from them with `meta.file_load_manifest` preventing double loads.
- **Compute:** Docker Compose services run on a single EC2 instance, a low-cost setup that can later move to managed services.
- **Access control:** IAM roles mirror the warehouse roles (`ROLE_INGEST`, `ROLE_TRANSFORM`, `ROLE_AI_READONLY`), so the AI layer only gets read-only access.
- **Observability:** application and pipeline logs go to CloudWatch, alongside the in-warehouse audit tables (`meta.pipeline_runs`, `meta.sql_audit_log`, `meta.ai_cost_log`).
- **Images:** Docker images are built, pushed to ECR, and pulled onto the EC2 instance for deployment.

---

## 7. dbt Transformations and Data Modeling

dbt turns Bronze tables into a star schema and pre-computed marts:

- **Bronze:** raw, typed warehouse tables.
- **Silver and SCD Type 2:** deduplicated entities, plus `dim_restaurants` history (`is_current`, `valid_from`, `valid_to`). Verified: 0 restaurant IDs with more than one `is_current = true` row.
- **`marts_staging` → Gold (`marts`):** all 112 dbt nodes run and pass tests in `marts_staging`, then the result is atomically promoted to 17 Gold tables, including `fct_orders`, `dim_restaurants`, `mart_daily_city_revenue`, `mart_restaurant_performance`, `mart_review_insights` and `mart_delivery_sla`.

Related: [examples/sample-dbt-model.sql](examples/sample-dbt-model.sql).

---

## 8. Airflow Orchestration

Six Airflow 3.0.x DAGs (`01_ingest_validate_lake` to `06_observability_and_cost`) cover ingestion, warehouse loading, dbt WAP promotion, AI enrichment, ChromaDB sync, and observability/cost telemetry. Each has retries, exponential backoff, execution timeouts and failure webhooks.

Related: [examples/sample-airflow-workflow.py](examples/sample-airflow-workflow.py).

---

## 9. AI and Review Intelligence

- **Incremental enrichment:** only reviews missing from `ai.review_enriched` are processed (`NOT EXISTS`), so reruns skip finished work. 246 reviews are enriched.
- **Extraction and dedup:** sentiment label, complaint category and a SimHash fingerprint for near-duplicates, all computed after PII scrubbing.
- **Dual inference path with cost control:** OpenAI structured outputs (`gpt-4o-mini`) when `OPENAI_API_KEY` is set, otherwise a deterministic local path at $0. Token counts and USD cost go to `meta.ai_cost_log`, capped by `OPENAI_MAX_COST_PER_RUN_USD` and a `$5.00` monthly budget (`OPENAI_MONTHLY_BUDGET_USD`).

Related: [docs/ai-and-rag.md](docs/ai-and-rag.md).

---

## 10. RAG Architecture

- **Vector store:** the 246 enriched reviews are indexed in ChromaDB with metadata filters (`city`, `sentiment_label`, `complaint_category`, `data_origin`).
- **Retrieval and grounding:** MMR picks diverse evidence. Retrieved text is wrapped in `<review_context>` XML so untrusted review content stays separate from system instructions, and answers must cite `[doc_id]`.
- **Hybrid router:** sends each question down an **Analytical** (SQL), **Qualitative** (RAG) or **Combined** path. Router accuracy is 91.7% on the offline eval set.

---

## 11. Secure Text-to-SQL

Every generated query (LLM or fallback) must pass a SQLGlot AST check before it runs:

1. **Single `SELECT` only.** DDL, DML (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`), `PRAGMA`, `COPY`, `ATTACH` and multi-statement input are rejected.
2. **Table allowlist, checked recursively** through CTEs, subqueries and joins against `config/allowed_sql_tables.yaml`. Only Gold `marts` tables are allowed; Bronze, Silver and `meta.*` are blocked.
3. **Bounded and read-only.** A row `LIMIT` is enforced and the query runs on a read-only DuckDB connection.
4. **Audited.** Allowed and blocked attempts are written to `meta.sql_audit_log`. Unsafe-SQL block rate on the offline eval set: 100%.

Related: [docs/text-to-sql-security.md](docs/text-to-sql-security.md).

---

## 12. FastAPI Backend

Nine endpoints: `/health`, `/ready`, `/api/v1/kpis/overview`, `/api/v1/restaurants/top`, `/api/v1/reviews/insights`, `/api/v1/governance/quality`, `/api/v1/analytics/command-centre`, `/api/v1/analytics/city-intelligence`, `/api/v1/chat/query`.

- **Security:** Bearer / `X-API-Key` auth using constant-time `hmac.compare_digest`, Pydantic v2 input limits (500 characters max), Request-ID headers, and sanitized error responses.
- **Startup and transport:** the hybrid AI router (and `chromadb`) is imported lazily on the first `/api/v1/chat/query` call, keeping server startup fast. `GZipMiddleware(minimum_size=1024)` shrinks responses.

Related: [examples/sample-api-request.json](examples/sample-api-request.json).

---

## 13. Streamlit Dashboard

Four workspaces, using `@st.cache_data` (30 s TTL for analytics, 10 s for `/health`, keyed by auth-token digest) and `@st.fragment` so interactive controls don't rerun the whole script.

### Command Centre
![Command Centre](screenshots/command-centre.png)
*Executive KPIs, dual-axis order and GMV trend, payment-rails donut, day × hour demand matrix, and pipeline events.*

### City Intelligence
![City Intelligence](screenshots/city-intelligence.png)
*`carto-positron` map with delivery, revenue and SLA overlays, weekday and hourly delivery-time distributions, and locality hotspots.*

### AI & Review Intelligence
![AI & Review Intelligence](screenshots/ai-review-intelligence.png)
*Copilot answering an analytical query (`Path: ANALYTICAL`, 179 ms, $0.000000) with the validated SQL, Gold-mart results, and sentiment/complaint breakdowns.*

### Platform Observability
![Platform Observability](screenshots/platform-observability.png)
*Data-quality score (99.93 / 100, 112/112 dbt nodes passing), pipeline run history, AI token/cost telemetry, and the Text-to-SQL audit trail.*

---

## 14. Governance, Security and Observability

- **Write–Audit–Publish:** Gold tables are built in `marts_staging`, audited by the 112 dbt nodes plus cross-layer reconciliation checks, and only then atomically promoted to `marts`. Composite DQ score: 99.93 / 100.
- **Freshness labels that don't mislead:** the top bar shows **Latest Data Date**, **Last Successful Run** and **Refreshed** separately, so batch data is never presented as real-time.

Related: [docs/governance-and-quality.md](docs/governance-and-quality.md).

---

## 15. Performance

Measured locally on Windows (`127.0.0.1`, DuckDB + ChromaDB) at commit `edf6ffb`:

| Metric | Before | After | Change |
|---|---|---|---|
| FastAPI cold import (`src.api.main`) | 4,793.60 ms | 819.95 ms | 5.85× faster (`chromadb` deferred) |
| Uvicorn cold boot (to `/health` 200) | 2,266.90 ms | 1,046.09 ms | 2.17× faster |
| `city-intelligence` response size | 37,224 B | 5,636 B (gzip) | 84.9% smaller |
| `reviews/insights` response size | 7,727 B | 986 B (gzip) | 87.2% smaller |
| `command-centre` response size | 6,597 B | 1,006 B (gzip) | 84.8% smaller |
| Streamlit `AppTest`: Command Centre warm rerun | 212.54 ms | 100.27 ms | 2.12× faster |
| Streamlit `AppTest`: AI sample query select | 149.37 ms | 91.47 ms | 1.63× faster |

**Warm API P50 latency (idle):**

| Endpoint | P50 |
|---|---|
| `/health` | 24.54 ms |
| `/api/v1/kpis/overview` | 26.71 ms |
| `/api/v1/analytics/command-centre` | 28.72 ms |
| `/api/v1/analytics/city-intelligence` | 32.51 ms |
| `/api/v1/reviews/insights` | 23.82 ms |
| `/api/v1/governance/quality` | 24.37 ms |
| `/api/v1/restaurants/top?limit=12` | 25.03 ms |
| `/api/v1/chat/query` | 161.75 ms (first call 1,085.19 ms due to lazy import) |

Related: [docs/performance.md](docs/performance.md).

---

## 16. Testing and Evaluation

| Check | Result |
|---|---|
| Full `pytest` (`unit`, `security`, `integration`) | 50 passed |
| `unit` + `security` only | 47 passed |
| `ruff check` / `ruff format --check` | Passed (44 files) |
| `mypy src` | Passed (33 files, 0 issues) |
| `py_compile` on `frontend/styles.py`, `frontend/app.py` | Passed |
| Hybrid router accuracy (offline eval) | 91.7% |
| Enrichment sentiment accuracy (offline eval) | 83.3% |
| Enrichment complaint classification (offline eval) | 100.0% |
| Unsafe SQL block rate (offline eval) | 100.0% |

Related: [docs/testing-and-evaluation.md](docs/testing-and-evaluation.md), [metrics/verified-results.md](metrics/verified-results.md).

---

## 17. Local Setup

This public showcase repo does not include the private application source (`src/`, `frontend/`, `airflow/`, `dbt_zomato/`). In the full private codebase, the stack runs locally at $0:

1. `python -m src.warehouse.local_pipeline_runner --days 5 --restaurants 120 --customers 600 --orders-per-day 180`
2. Incremental review enrichment and ChromaDB sync (`ai.review_enriched`, `chroma_data/`)
3. `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` and `streamlit run frontend/app.py`

Related: [docs/local-setup-overview.md](docs/local-setup-overview.md).

---

## 18. Limitations

- **Browser-side timing not measured.** Headless Chromium profiling timed out before the page mounted. Server-side Streamlit `AppTest` and FastAPI numbers are verified; client-side rendering and map-tile load times are not.
- **Small synthetic scale.** Benchmarks come from a single-node demo (990 orders, 120 restaurants, 246 reviews), not production-scale data.
- **Snowflake and live-LLM paths not run end to end.** The AWS deployment (section 6.1) is deployed and tested, but the Snowflake and live OpenAI code paths are implemented and unit-tested only. Performance benchmarks in section 15 were measured on the local stack, not on AWS.

Related: [docs/limitations.md](docs/limitations.md).

---

## 19. Author

**Shivansh Kumar**

- Website: [shivanshonline.in](https://shivanshonline.in)
- Portfolio: [portfolio.shivanshonline.in](https://portfolio.shivanshonline.in)
- LinkedIn: [shivansh-kumar-adi](https://www.linkedin.com/in/shivansh-kumar-adi)
- GitHub: [shivansh-kumar-adi/unified-restaurant-data-platform](https://github.com/shivansh-kumar-adi/unified-restaurant-data-platform)
