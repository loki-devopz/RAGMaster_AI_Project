from app.rag.chunking import split_text

def test_chunking_returns_text():
    chunks = split_text("A " * 100, chunk_size=50, overlap=10)
    assert chunks
    assert all(chunk.strip() for chunk in chunks)
