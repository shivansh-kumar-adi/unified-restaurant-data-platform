# Data Engineering & Four-Zone Lake

## 8-Domain Contract Ingestion
Each domain passes through Pandera contract validation before landing in the curated Parquet layer:
- **Entities:** `restaurants`, `menus`, `reviews`, `customers`, `orders`, `order_items`, `payments`, `delivery_events`.
- **PII Protection:** Sensitive fields (`password` on `customers`) are dropped at ingestion; contact/identity tokens are scrubbed or salted (`PII_HASH_SALT`). In the audited run, **75 PII tokens** were redacted.
- **Dead-Letter Quarantine:** **22 invalid records** were isolated in `quarantine/` with structured failure metadata rather than halting batch ingestion.
- **Deduplication:** **5 duplicate records** were dropped before warehouse loading.

## Four-Zone Data Lake
- `raw/`: Unmodified batch arrivals + SHA-256 checksums.
- `validated/`: Schema-compliant, PII-scrubbed records.
- `quarantine/`: Failed contract records for inspection and replay.
- `curated/`: Partitioned Snappy Parquet files (**47 Parquet files** in the audited local lake).
