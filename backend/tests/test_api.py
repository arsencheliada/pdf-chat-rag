from tests.conftest import make_pdf


def upload(client, data: bytes, name: str = "handbook.pdf"):
    return client.post("/api/documents", files={"file": (name, data, "application/pdf")})


def test_upload_reports_pages_and_chunks(client, handbook_pdf):
    response = upload(client, handbook_pdf)
    assert response.status_code == 201
    body = response.json()
    assert body["pages"] == 3
    assert body["chunks"] == 3
    assert client.get("/api/documents").json()[0]["id"] == body["id"]


def test_answer_cites_the_right_page(client, handbook_pdf):
    document_id = upload(client, handbook_pdf).json()["id"]
    response = client.post("/api/chat", json={"document_id": document_id, "question": "How many vacation days per year?"})
    assert response.status_code == 200
    body = response.json()
    assert "24 vacation days" in body["answer"]
    assert body["sources"][0]["page"] == 2
    assert body["provider"] == "local"


def test_questions_are_scoped_to_one_document(client, handbook_pdf):
    other_id = upload(client, make_pdf(["Pizza recipe.\nBake at 250 degrees for 10 minutes."]), "pizza.pdf").json()["id"]
    upload(client, handbook_pdf)
    body = client.post("/api/chat", json={"document_id": other_id, "question": "How many vacation days?"}).json()
    assert {source["page"] for source in body["sources"]} == {1}
    assert "vacation" not in " ".join(source["text"] for source in body["sources"]).lower()


def test_non_pdf_is_rejected(client):
    response = client.post("/api/documents", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert response.status_code == 415


def test_broken_pdf_is_rejected(client):
    assert upload(client, b"%PDF-broken").status_code == 422


def test_unknown_document(client):
    assert client.post("/api/chat", json={"document_id": "nope", "question": "hi there"}).status_code == 404
    assert client.delete("/api/documents/nope").status_code == 404


def test_delete_document(client, handbook_pdf):
    document_id = upload(client, handbook_pdf).json()["id"]
    assert client.delete(f"/api/documents/{document_id}").status_code == 204
    assert client.get("/api/documents").json() == []
