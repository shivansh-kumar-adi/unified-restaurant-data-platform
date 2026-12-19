# Performance Engineering & Benchmarks

## Measured Idle Baselines (`edf6ffb`, Local Windows DuckDB + ChromaDB)

| Metric | Before Optimization | After Optimization (`edf6ffb`) | Improvement |
|---|---|---|---|
| FastAPI cold import (`src.api.main`) | `4,793.60 ms` | **`819.95 ms`** | **5.85× faster** (`chromadb` lazy-loaded) |
| Uvicorn cold boot (to `/health` `200`) | `2,266.90 ms` | **`1,046.09 ms`** | **2.17× faster** |
| `/api/v1/analytics/city-intelligence` wire size | `37,224 B` | **`5,636 B`** (`gzip`) | **84.9% smaller** |
| `/api/v1/reviews/insights` wire size | `7,727 B` | **`986 B`** (`gzip`) | **87.2% smaller** |
| `/api/v1/analytics/command-centre` wire size | `6,597 B` | **`1,006 B`** (`gzip`) | **84.8% smaller** |
| Streamlit `AppTest` Command Centre warm rerun | `212.54 ms` | **`100.27 ms`** | **2.12× faster** |
| Streamlit `AppTest` AI sample query select | `149.37 ms` | **`91.47 ms`** | **1.63× faster** |

### Warm API Endpoint P50s (Idle)
- `/health`: `24.54 ms`
- `/api/v1/kpis/overview`: `26.71 ms`
- `/api/v1/analytics/command-centre`: `28.72 ms`
- `/api/v1/analytics/city-intelligence`: `32.51 ms`
- `/api/v1/reviews/insights`: `23.82 ms`
- `/api/v1/governance/quality`: `24.37 ms`
- `/api/v1/restaurants/top?limit=12`: `25.03 ms`
- `/api/v1/chat/query`: `1,085.19 ms` (1st lazy-import call) → **`161.75 ms`** warm P50

## Methodology & Scope Caveats
- **DuckDB Queries:** `EXPLAIN ANALYZE` measured `2.28 ms – 14.81 ms` single-query execution and `121.83 ms` for 16 concurrent read-only queries across 8 threads; pre-aggregated extra tables were evaluated and rejected as unnecessary complexity.
- **Browser Profiling Unmeasured:** Real headless Chromium CDP profiling timed out at `25.0 s` before initial DOM selectors mounted; browser-side DOM rendering and live `carto-positron` map-tile timings are **not** claimed.
- **Local vs. Production:** Numbers above reflect single-machine local demo volume (`990` orders, `120` active restaurants, `246` reviews) and should not be extrapolated directly to multi-terabyte cloud clusters.
