# Domain Documents — RAG Knowledge Base

Place your PDF documents here. ORDAEU will automatically index them into ChromaDB on first run.

## What to put here

These are the **financial knowledge documents** that power the RAG system.
The more relevant PDFs you add, the more grounded and accurate the Financial Planner
and Market Research agents will be.

### Recommended documents

| Document Type                     | Why it helps                                          |
|-----------------------------------|-------------------------------------------------------|
| Personal finance guides           | Budgeting, debt payoff strategies, emergency funds    |
| Investment basics (ETFs, Roth IRA)| Answering savings and investment questions            |
| Loan / mortgage explainers        | Amortization, refinancing, interest calculations      |
| Tax planning guides               | Deductions, filing basics, retirement accounts        |
| Consumer financial protection docs| CFPB guides on debt, credit, and financial rights     |

### Free public sources

- **CFPB (Consumer Financial Protection Bureau)**: https://www.consumerfinance.gov/consumer-tools/
- **IRS Publications**: https://www.irs.gov/publications
- **Investor.gov (SEC)**: https://www.investor.gov/introduction-investing
- **Khan Academy Finance PDFs**: https://www.khanacademy.org/economics-finance-domain

## How indexing works

1. On startup, `src/RAG/index.py::ensure_index()` checks whether the PDFs in this
   folder have changed since the last run (via MD5 hash of filenames + mtimes).
2. If documents are new or modified, it re-indexes everything into `data/chroma_db/`.
3. If nothing changed, the existing vector store is reused instantly — no re-embedding cost.

## Without any documents

The system runs fine with an empty `src/docs/` folder.
- RAG-based queries fall back to the Financial Planner Agent's parametric LLM knowledge.
- TC005 (Graceful Degradation) specifically tests this path.
- Hallucination rates will be slightly higher since responses are not source-grounded.

## File size limits

ChromaDB handles large corpora well. For the research prototype:
- Recommended: 5–20 PDFs, each under 50 MB
- Each PDF is semantically chunked before embedding (chunk size ~1,000 chars)
- Embeddings are cached — re-runs after the first indexing are fast
