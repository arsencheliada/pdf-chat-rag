import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-4o-mini")
QDRANT_URL = os.getenv("QDRANT_URL", ":memory:")  # e.g. http://qdrant:6333 in Docker
COLLECTION = os.getenv("QDRANT_COLLECTION", "chunks")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
TOP_K = 4
MAX_UPLOAD_MB = 20
