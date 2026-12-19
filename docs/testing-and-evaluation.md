# Testing & Offline Evaluation Results

## Automated Verification (`edf6ffb`)
- **Full `pytest` Suite (`tests/unit`, `tests/security`, `tests/integration`):** **50 passed**
- **Isolated Unit + Security Suite (`tests/unit`, `tests/security`):** **47 passed**
- **Lint (`ruff check src tests frontend`):** Passed
- **Format (`ruff format --check src tests frontend`):** Passed (`44` files formatted)
- **Type Checking (`mypy src`):** Passed (`33` source files, 0 issues)
- **Bytecode Compile (`py_compile`):** Passed

## Offline AI & Security Evaluation (`evals/run_evals.py`)
- **Router Accuracy:** **91.7%**
- **Enrichment Sentiment Accuracy:** **83.3%**
- **Enrichment Complaint Classification Accuracy:** **100.0%**
- **Unsafe SQL Block Rate:** **100.0%**
