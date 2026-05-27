import pytest

from app.pdf import InvalidPdfError, chunk_document, extract_pages, split_page


def test_short_text_is_one_chunk():
    assert split_page("Hello world.") == ["Hello world."]


def test_long_text_is_split_with_overlap():
    text = " ".join(f"word{i}" for i in range(600))
    chunks = split_page(text, size=500, overlap=100)
    assert len(chunks) > 1
    assert all(len(chunk) <= 500 for chunk in chunks)
    assert chunks[0][-50:].split()[-1] in chunks[1]  # overlap keeps context between chunks


def test_chunks_keep_page_numbers():
    chunks = chunk_document(["first page", "", "third page"])
    assert [(c.page, c.text) for c in chunks] == [(1, "first page"), (3, "third page")]


def test_garbage_is_not_a_pdf():
    with pytest.raises(InvalidPdfError):
        extract_pages(b"definitely not a pdf")
