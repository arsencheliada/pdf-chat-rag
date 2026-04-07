import uuid
from dataclasses import dataclass

from qdrant_client import QdrantClient, models

from .pdf import Chunk


@dataclass(frozen=True)
class Hit:
    document_id: str
    page: int
    text: str
    score: float


class VectorStore:
    """Thin wrapper over Qdrant. `:memory:` runs Qdrant in-process (local dev and tests)."""

    def __init__(self, url: str, collection: str, dimensions: int) -> None:
        self._client = QdrantClient(location=url) if url == ":memory:" else QdrantClient(url=url)
        self._collection = collection
        if not self._client.collection_exists(collection):
            self._client.create_collection(
                collection,
                vectors_config=models.VectorParams(size=dimensions, distance=models.Distance.COSINE),
            )

    def add(self, document_id: str, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        points = [
            models.PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={"document_id": document_id, "page": chunk.page, "text": chunk.text},
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ]
        self._client.upsert(self._collection, points=points)

    def search(self, vector: list[float], document_id: str, limit: int) -> list[Hit]:
        result = self._client.query_points(
            self._collection,
            query=vector,
            limit=limit,
            query_filter=self._by_document(document_id),
        )
        return [
            Hit(p.payload["document_id"], p.payload["page"], p.payload["text"], p.score) for p in result.points
        ]

    def delete_document(self, document_id: str) -> None:
        self._client.delete(self._collection, points_selector=models.FilterSelector(filter=self._by_document(document_id)))

    @staticmethod
    def _by_document(document_id: str) -> models.Filter:
        return models.Filter(
            must=[models.FieldCondition(key="document_id", match=models.MatchValue(value=document_id))]
        )
