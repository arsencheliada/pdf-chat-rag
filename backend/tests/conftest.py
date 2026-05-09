import io

import pytest
from fastapi.testclient import TestClient
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from app.main import app, get_rag
from app.providers import LocalProvider
from app.rag import RagService
from app.store import VectorStore


def make_pdf(pages: list[str]) -> bytes:
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    for text in pages:
        y = 800
        for line in text.split("\n"):
            pdf.drawString(50, y, line)
            y -= 16
        pdf.showPage()
    pdf.save()
    return buffer.getvalue()


@pytest.fixture()
def client():
    provider = LocalProvider()
    rag = RagService(provider, VectorStore(":memory:", "test", provider.dimensions))
    app.dependency_overrides[get_rag] = lambda: rag
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def handbook_pdf() -> bytes:
    return make_pdf(
        [
            "Employee handbook.\nOffice hours are from 9 am to 6 pm.",
            "Vacation policy.\nEvery employee gets 24 vacation days per year.\nUnused days expire in March.",
            "Equipment.\nLaptops are replaced every three years.",
        ]
    )
