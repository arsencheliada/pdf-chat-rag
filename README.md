# Chat with PDF

Upload a PDF and ask questions about it. Answers come from the document only and cite the pages they are based on.

**Stack:** FastAPI · Qdrant (vector DB) · OpenAI (embeddings + chat) · pypdf · React 19 + TypeScript · Docker Compose · pytest

## How it works

1. **Ingest:** the PDF is read page by page and split into ~900-character chunks with 150 characters of overlap, cut at sentence or word boundaries. Each chunk keeps its page number.
2. **Index:** chunks are embedded and stored in Qdrant together with `document_id` and `page`.
3. **Ask:** the question is embedded, the top 4 chunks *of the selected document* are retrieved, and the LLM answers using only those excerpts, citing them as `[1]`, `[2]`.
4. **Show:** the UI renders the answer with clickable source chips (`[1] page 2`) that reveal the exact excerpt.

### Works without an API key

The AI part sits behind a small `Provider` interface (`providers.py`):

- `OPENAI_API_KEY` set: OpenAI `text-embedding-3-small` + `gpt-4o-mini` (both configurable).
- No key: a local hashing embedder and an extractive answer (best-matching sentences with citations). The whole app still runs, and this is what the tests use, so they are fast, free and deterministic.

## Run with Docker

```bash
cp .env.example .env        # optionally put your OpenAI key there
docker compose up --build
```

- Frontend: http://localhost:5173
- API + Swagger: http://localhost:8000/docs
- Qdrant dashboard: http://localhost:6333/dashboard

## Run locally

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload        # uses in-process Qdrant (:memory:)

cd frontend                           # second terminal
npm install
npm run dev
```

## Tests

```bash
cd backend
pytest
```

11 tests: chunking and overlap, page numbers, invalid files (wrong type `415`, broken PDF `422`), the right page cited for a question, questions scoped to one document, delete. Test PDFs are generated on the fly with reportlab.

## API

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/documents` | Upload a PDF (multipart `file`, up to 20 MB) |
| `GET` | `/api/documents` | Uploaded documents |
| `DELETE` | `/api/documents/{id}` | Delete a document and its vectors |
| `POST` | `/api/chat` | `{ "document_id", "question" }` → `{ "answer", "sources", "provider" }` |

## Limitations and next steps

- Document metadata is kept in memory; vectors survive a restart in Qdrant, the document list does not. Next step: store metadata in Postgres.
- Scanned PDFs without a text layer are rejected; OCR (e.g. Tesseract) would cover them.
- Streaming answers (SSE) and chat history per document would improve UX.
- Retrieval quality could be measured with a small eval set (question → expected page).

## Author

Arsen Cheliada
