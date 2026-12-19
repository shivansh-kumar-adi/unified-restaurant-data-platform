# Text-to-SQL Security (SQLGlot AST Guardrail)

Natural-language analytical queries are never executed blindly against the warehouse. Every generated SQL query must pass a deterministic **SQLGlot AST** gate:

1. **Single-Statement `SELECT` Enforcement:** Rejects `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `COPY`, `ATTACH`, `PRAGMA`, and multi-statement payloads.
2. **Recursive Table Allowlisting:** Traverses every AST node—including CTEs (`WITH`), subqueries, and `JOIN`s—and verifies every referenced table exists in `config/allowed_sql_tables.yaml` (Gold marts only; Bronze, Silver, and `meta.*` system tables are blocked).
3. **Automatic Row `LIMIT`:** Injects or caps `LIMIT` to prevent unbounded scans.
4. **Read-Only Warehouse Connection:** Executes via `duckdb.connect(..., read_only=True)`.
5. **Audit Trail:** Logs every allowed and blocked query (`ast_validation`, `block_reason`, `latency_ms`) to `meta.sql_audit_log`.
6. **Verified Block Rate:** **100.0%** unsafe SQL block rate on adversarial evaluation payloads.
