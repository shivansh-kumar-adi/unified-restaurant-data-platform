# Data Warehouse, dbt Modeling & SCD Type 2

## Dual-Target Design (DuckDB + Snowflake)
- **Local / CI Target:** DuckDB (`data/zomato_local.duckdb`) executes the full Medallion + WAP pipeline at **$0** cost.
- **Cloud Target:** AWS S3 + Snowflake DDLs and role-based access definitions (`ROLE_INGEST`, `ROLE_TRANSFORM`, `ROLE_AI_READONLY`) maintain parity.
- **Permanent Idempotency:** `meta.file_load_manifest` records SHA-256 file hashes permanently, eliminating Snowflake's 64-day `COPY INTO` metadata expiration risk.

## Medallion Layers & SCD Type 2
- **Bronze:** Raw typed landing tables.
- **Silver:** Deduplicated entities and **SCD Type 2** snapshots (`dim_restaurants` tracks historical changes with `is_current`, `valid_from`, `valid_to`; `0` duplicate `is_current = true` IDs verified in audit).
- **Gold (`marts`):** 17 promoted analytics tables (`fct_orders`, `dim_restaurants`, `mart_daily_city_revenue`, `mart_restaurant_performance`, `mart_review_insights`, `mart_delivery_sla`, etc.) backed by **112/112** passing dbt nodes.
