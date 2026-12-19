# Data Governance, Quality & Write–Audit–Publish (WAP)

## Write–Audit–Publish (WAP)
1. **Write:** dbt builds all mart models into `marts_staging`.
2. **Audit:** **112 dbt tests** + cross-layer row-count and revenue reconciliation checks execute on `marts_staging`.
3. **Publish:** Only after all gates pass are tables atomically promoted to `marts` (**17 Gold tables promoted**).

## Observability & Freshness
- `meta.pipeline_runs`: Tracks DAG run IDs, ingested/quarantined row counts, status, and duration.
- `meta.data_quality_scores`: Composite DQ score (**99.93 / 100** in the audited run).
- **Honest Freshness:** The UI explicitly separates **Latest Data Date** (`max(order_date)`), **Last Successful Run**, and **Refreshed** timestamp so historical batch data is never misrepresented as real-time streaming.
