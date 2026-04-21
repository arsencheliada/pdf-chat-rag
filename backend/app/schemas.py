from datetime import datetime

from pydantic import BaseModel, Field


class DocumentOut(BaseModel):
    id: str
    filename: str
    pages: int
    chunks: int
    uploaded_at: datetime


class ChatRequest(BaseModel):
    document_id: str
    question: str = Field(min_length=2, max_length=2000)


class Source(BaseModel):
    index: int
    page: int
    text: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    provider: str
