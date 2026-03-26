"""Embeddings and answer generation behind one small interface.

With OPENAI_API_KEY set, OpenAI models are used. Without it the app still works end to end with
a local hashing embedder and an extractive answer, which is also what the tests run against.
"""

import hashlib
import re
from typing import Protocol

import numpy as np

from .config import CHAT_MODEL, EMBEDDING_MODEL, OPENAI_API_KEY

WORD = re.compile(r"\w+", re.UNICODE)


class Provider(Protocol):
    name: str
    dimensions: int

    def embed(self, texts: list[str]) -> list[list[float]]: ...

    def answer(self, question: str, contexts: list[str]) -> str: ...


SYSTEM_PROMPT = (
    "You answer questions about a document using only the numbered excerpts provided. "
    "Cite excerpts inline like [1] or [2]. If the excerpts do not contain the answer, say so plainly. "
    "Answer in the language of the question."
)


class OpenAIProvider:
    name = "openai"
    dimensions = 1536

    def __init__(self, api_key: str) -> None:
        from openai import OpenAI

        self._client = OpenAI(api_key=api_key)

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self._client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
        return [item.embedding for item in response.data]

    def answer(self, question: str, contexts: list[str]) -> str:
        excerpts = "\n\n".join(f"[{i}] {text}" for i, text in enumerate(contexts, 1))
        completion = self._client.chat.completions.create(
            model=CHAT_MODEL,
            temperature=0.1,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Excerpts:\n{excerpts}\n\nQuestion: {question}"},
            ],
        )
        return completion.choices[0].message.content or ""


class LocalProvider:
    """Offline fallback: hashed bag-of-words vectors and the most relevant sentences as the answer."""

    name = "local"
    dimensions = 512

    def _vector(self, text: str) -> np.ndarray:
        vector = np.zeros(self.dimensions)
        for word in WORD.findall(text.lower()):
            index = int(hashlib.md5(word.encode()).hexdigest(), 16) % self.dimensions
            vector[index] += 1.0
        norm = np.linalg.norm(vector)
        return vector / norm if norm else vector

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._vector(text).tolist() for text in texts]

    def answer(self, question: str, contexts: list[str]) -> str:
        question_words = set(WORD.findall(question.lower()))
        scored: list[tuple[int, int, str]] = []
        for source, text in enumerate(contexts, 1):
            for sentence in re.split(r"(?<=[.!?])\s+", text):
                overlap = len(question_words & set(WORD.findall(sentence.lower())))
                if overlap:
                    scored.append((overlap, source, sentence.strip()))
        if not scored:
            return "I could not find this in the document."
        best = sorted(scored, key=lambda item: item[0], reverse=True)[:2]
        return " ".join(f"{sentence} [{source}]" for _, source, sentence in best)


def make_provider() -> Provider:
    return OpenAIProvider(OPENAI_API_KEY) if OPENAI_API_KEY else LocalProvider()
