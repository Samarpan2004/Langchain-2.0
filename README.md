# DocChat V5.0 — Production RAG

Upload PDFs, ask questions, get streamed answers with clickable citations (opens the PDF at the cited page).

## Run
```bash
docker compose up -d                      # Postgres + pgvector
cd backend-java
set OPENAI_API_KEY=...                    # Windows PowerShell: $env:OPENAI_API_KEY="..."
mvn spring-boot:run
```
Open http://localhost:8000

## What's built
| Spec item | Where |
|---|---|
| Upload → parse → chunk → embed → index, with job status | `Ingest.java`, `/api/documents` (queued / processing / completed / failed) |
| Fixed, recursive, semantic chunking | `Chunking.java` |
| Hybrid retrieval (pgvector + full-text, RRF) | `Retrieval.java` |
| Cross-encoder reranking (optional) | `RERANK=true` |
| Metadata filters | document IDs and page range in `/api/chat` |
| Typed citations (doc, chunk, page, offsets, quote) | `Schemas.Citation`, `Chat.extractCitations` |
| SSE streaming | `/api/chat` events: `token`, `citations`, `done`, `error` |
| Hit@K and MRR | Java evaluation harness |

## Honest notes
- Lexical search uses Postgres `ts_rank_cd`, which is **not BM25**. For true BM25, swap `_fts_search` for a ParadeDB `pg_search` query.
- Ingestion uses Spring `@Async`.
- Scanned PDFs need OCR (not included). Passwords/auth arrive in V8.0.
- Citation highlighting uses the browser's built-in PDF viewer (`#page=N&search=`); behaviour varies by browser. The quoted passage is always shown under the viewer.

## V5.0 evaluation
1. Upload the same PDF three times, once per strategy.
2. Add 30 evaluation questions to the Java evaluation harness.
3. Record Hit@5 and MRR per strategy in this README.
