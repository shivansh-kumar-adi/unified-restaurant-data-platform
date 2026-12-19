# AI Enrichment, ChromaDB & Grounded RAG

## Incremental Review Enrichment
- Uses a `NOT EXISTS` / incremental watermark pattern so already-enriched reviews in `ai.review_enriched` are never reprocessed (**246 reviews enriched**).
- Extracts structured sentiment, complaint category, and **SimHash** near-duplicate fingerprints while scrubbing PII.
- Runs with OpenAI structured outputs when `OPENAI_API_KEY` is active, or falls back deterministically to a local **$0** rule/lexical pipeline.
- Logs every call's token counts and USD cost to `meta.ai_cost_log`, enforced by `OPENAI_MAX_COST_PER_RUN_USD` and `OPENAI_MONTHLY_BUDGET_USD`.

## ChromaDB & Grounded RAG
- **246 vectors** persisted in ChromaDB with metadata filters (`city`, `sentiment_label`, `complaint_category`, `data_origin`).
- Retrieval uses **Maximal Marginal Relevance (MMR)** to diversify review excerpts.
- Retrieved reviews are wrapped in `<review_context>` XML tags with strict prompt-injection separation and must cite `[doc_id]` identifiers.
