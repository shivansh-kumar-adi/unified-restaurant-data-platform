# Verified Audit Results (`edf6ffb`)

## Data Engineering
- Raw records processed: **10,813**
- Valid loaded records: **10,786**
- Quarantined records: **22**
- Duplicate records dropped: **5**
- PII tokens redacted: **75**
- dbt nodes passed: **112 / 112**
- Data quality score: **99.93 / 100**
- Gold tables promoted: **17**
- Parquet files in audited lake: **47**

## AI & Security
- Reviews enriched: **246**
- Vectors indexed in ChromaDB: **246**
- Router accuracy: **91.7%**
- Sentiment accuracy: **83.3%**
- Complaint classification accuracy: **100.0%**
- Unsafe SQL block rate: **100.0%**

## Testing & Static Quality
- Full `pytest` suite (`tests/`): **50 passed**
- Isolated `unit` + `security` `pytest`: **47 passed**
- `ruff check`: **Passed**
- `ruff format --check`: **Passed (44 files)**
- `mypy src`: **Passed (33 source files)**
- `py_compile`: **Passed**

## Idle Performance Baselines
- FastAPI cold import: **819.95 ms**
- Uvicorn cold boot: **1,046.09 ms**
- Warm API P50s: `/health` **24.54 ms**, `/api/v1/kpis/overview` **26.71 ms**, `/api/v1/analytics/command-centre` **28.72 ms**, `/api/v1/analytics/city-intelligence` **32.51 ms**, `/api/v1/reviews/insights` **23.82 ms**, `/api/v1/governance/quality` **24.37 ms**, `/api/v1/restaurants/top?limit=12` **25.03 ms**, `/api/v1/chat/query` **161.75 ms** (warm P50 after **1,085.19 ms** 1st lazy-import call)
- `GZip` compression: **78.1% – 87.2%** payload reduction
- Streamlit `AppTest` Command Centre warm: **100.27 ms**
- Streamlit `AppTest` AI sample select: **91.47 ms**
- Browser DOM / live map-tile timing: **Unmeasured** (headless CDP timed out before initial DOM selectors mounted)
