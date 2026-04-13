from functools import lru_cache

from fastapi import Depends, FastAPI, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware

from .config import COLLECTION, CORS_ORIGINS, MAX_UPLOAD_MB, QDRANT_URL
from .pdf import InvalidPdfError
from .providers import make_provider
from .rag import DocumentNotFoundError, EmptyDocumentError, RagService
from .schemas import ChatRequest, ChatResponse, DocumentOut
from .store import VectorStore

app = FastAPI(title="Chat with PDF", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])


@lru_cache
def get_rag() -> RagService:
    provider = make_provider()
    return RagService(provider, VectorStore(QDRANT_URL, f"{COLLECTION}_{provider.name}", provider.dimensions))


@app.get("/health")
def health(rag: RagService = Depends(get_rag)) -> dict[str, str]:
    return {"status": "ok", "provider": rag.provider.name}


@app.post("/api/documents", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
async def upload(file: UploadFile, rag: RagService = Depends(get_rag)) -> DocumentOut:
    if file.content_type != "application/pdf" and not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Only PDF files are supported")
    data = await file.read()
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, f"File is larger than {MAX_UPLOAD_MB} MB")
    try:
        return rag.ingest(file.filename or "document.pdf", data)
    except InvalidPdfError:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "The file is not a valid PDF")
    except EmptyDocumentError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error))


@app.get("/api/documents", response_model=list[DocumentOut])
def list_documents(rag: RagService = Depends(get_rag)) -> list[DocumentOut]:
    return sorted(rag.documents.values(), key=lambda d: d.uploaded_at, reverse=True)


@app.delete("/api/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: str, rag: RagService = Depends(get_rag)) -> None:
    try:
        rag.delete(document_id)
    except DocumentNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest, rag: RagService = Depends(get_rag)) -> ChatResponse:
    try:
        return rag.ask(request.document_id, request.question)
    except DocumentNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
