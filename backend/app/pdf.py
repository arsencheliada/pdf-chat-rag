import io
import re
from dataclasses import dataclass

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from .config import CHUNK_OVERLAP, CHUNK_SIZE


class InvalidPdfError(Exception):
    pass


@dataclass(frozen=True)
class Chunk:
    page: int
    text: str


def extract_pages(data: bytes) -> list[str]:
    try:
        reader = PdfReader(io.BytesIO(data))
        return [re.sub(r"\s+", " ", page.extract_text() or "").strip() for page in reader.pages]
    except (PdfReadError, ValueError) as error:
        raise InvalidPdfError(str(error)) from error


def split_page(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Splits text into overlapping windows, preferring to cut at a sentence or word boundary."""
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            boundary = max(text.rfind(". ", start, end), text.rfind(" ", start, end))
            if boundary > start + size // 2:
                end = boundary + 1
        chunks.append(text[start:end].strip())
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return [chunk for chunk in chunks if chunk]


def chunk_document(pages: list[str]) -> list[Chunk]:
    return [Chunk(page=number, text=part) for number, text in enumerate(pages, 1) for part in split_page(text)]
