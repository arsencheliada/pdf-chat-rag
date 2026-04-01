import uuid
from datetime import datetime, timezone

from .config import TOP_K
from .pdf import chunk_document, extract_pages
from .providers import Provider
from .schemas import ChatResponse, DocumentOut, Source
from .store import VectorStore


class EmptyDocumentError(Exception):
    pass


class DocumentNotFoundError(Exception):
    pass


class RagService:
    def __init__(self, provider: Provider, store: VectorStore) -> None:
        self.provider = provider
        self.store = store
        self.documents: dict[str, DocumentOut] = {}

    def ingest(self, filename: str, data: bytes) -> DocumentOut:
        pages = extract_pages(data)
        chunks = chunk_document(pages)
        if not chunks:
            raise EmptyDocumentError("No extractable text (scanned PDF?)")
        document_id = uuid.uuid4().hex
        self.store.add(document_id, chunks, self.provider.embed([chunk.text for chunk in chunks]))
        document = DocumentOut(
            id=document_id,
            filename=filename,
            pages=len(pages),
            chunks=len(chunks),
            uploaded_at=datetime.now(timezone.utc),
        )
        self.documents[document_id] = document
        return document

    def ask(self, document_id: str, question: str) -> ChatResponse:
        if document_id not in self.documents:
            raise DocumentNotFoundError(document_id)
        [query_vector] = self.provider.embed([question])
        hits = self.store.search(query_vector, document_id, TOP_K)
        answer = self.provider.answer(question, [hit.text for hit in hits])
        sources = [Source(index=i, page=h.page, text=h.text, score=round(h.score, 3)) for i, h in enumerate(hits, 1)]
        return ChatResponse(answer=answer, sources=sources, provider=self.provider.name)

    def delete(self, document_id: str) -> None:
        if self.documents.pop(document_id, None) is None:
            raise DocumentNotFoundError(document_id)
        self.store.delete_document(document_id)
