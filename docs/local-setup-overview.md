# Local Architecture & Execution Overview

This public showcase repository omits the private application source code (`src/`, `frontend/`, `airflow/`, `dbt_zomato/`). In the complete private repository, the platform runs end-to-end locally at **$0** cost:

1. **Generate & Validate Data:** Synthetic 8-domain generator + Pandera contracts + 4-zone Parquet lake + DuckDB load.
2. **Build Medallion & WAP:** dbt builds `bronze` → `silver` (SCD2) → `marts_staging` (112 nodes) → atomic promotion to `marts` (17 Gold tables).
3. **Enrich & Index AI Layer:** Incremental review enrichment (`ai.review_enriched`) + ChromaDB vector persistence (`246` vectors).
4. **Serve API & UI:** FastAPI (`uvicorn` on `:8000`) + Streamlit (`:8501`) with `GZip` compression and `@st.fragment` / `@st.cache_data` optimization.
