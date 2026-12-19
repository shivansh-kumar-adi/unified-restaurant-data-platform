# System Architecture

The **Unified Restaurant Data Platform** follows a dual-target lakehouse architecture designed for deterministic local reproducibility (**DuckDB + ChromaDB**) and cloud parity (**AWS S3 + Snowflake**).

![System Architecture](../architecture/system-architecture.png)

## End-to-End Flow
1. **Data Sources (8 Domains):** `restaurants`, `menus`, `reviews`, `customers`, `orders`, `order_items`, `payments`, `delivery_events`.
2. **Ingestion & Validation:** Pandera schema contracts, PII redaction/salted hashing (`password` stripped on `customers`), and SHA-256 manifest checks.
3. **Four-Zone Data Lake:** `raw/` → `validated/` → `quarantine/` (dead-letter) → `curated/` (Snappy Parquet).
4. **Analytical Warehouse:** DuckDB locally or Snowflake in cloud, guarded by `meta.file_load_manifest` for permanent idempotency.
5. **dbt Medallion & SCD2:** Bronze → Silver (SCD2 `dim_restaurants`) → `marts_staging` (112 dbt nodes) → atomic WAP promotion to 17 Gold `marts`.
6. **Airflow Orchestration:** DAGs `01`–`06` with retries, exponential backoff, execution timeouts, and failure webhooks.
7. **AI, RAG & Secure Text-to-SQL:** Incremental review enrichment (`ai.review_enriched`), ChromaDB MMR retrieval with `[doc_id]` citations, and SQLGlot AST SELECT-only Text-to-SQL.
8. **FastAPI + Streamlit:** Authenticated, GZip-compressed REST API serving four frozen analytical workspaces.

## Cross-Cutting Pillars
- **Governance & Quality:** WAP gating (`112/112` dbt tests, `99.93/100` DQ score), reconciliation checks, dead-letter quarantine.
- **Security & Privacy:** SQLGlot recursive AST allowlist (`100%` unsafe SQL block rate), `<review_context>` XML sandboxing, PII scrubbing, Bearer/API-Key auth.
- **Observability & FinOps:** `meta.pipeline_runs`, `meta.sql_audit_log`, `meta.ai_cost_log` (`$5.00/mo` cap), Request-ID correlation, and distinct freshness timestamps.
