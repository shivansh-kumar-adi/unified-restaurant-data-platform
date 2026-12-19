# Known Limitations

1. **Browser-Level DOM & Map-Tile Profiling Unmeasured:** Headless Chromium CDP profiling timed out before initial DOM selectors mounted; server-side Streamlit `AppTest` (`exc=0`) and FastAPI benchmarks are verified, while client-side tile/WebGL timings remain unmeasured.
2. **Synthetic Operational Data:** Restaurant reference names originate from public Kaggle uploads; orders, payments, and delivery events are synthetically generated (`data_origin = 'synthetic'`).
3. **Local Demo Scale:** Verified benchmarks reflect local DuckDB + ChromaDB demo volumes rather than production multi-node Snowflake/S3 loads.
4. **Cloud & Live LLM Paths:** Snowflake, AWS S3, and OpenAI live inference paths are implemented and unit-tested; end-to-end execution was verified on the local `$0` deterministic stack.
5. **Streamlit Deprecation Warning:** Streamlit logs non-blocking `use_container_width` deprecation warnings (`to be removed after 2025-12-31`).
