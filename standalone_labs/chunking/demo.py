from app.rag.chunking import split_text
sample = "RAG combines retrieval with generation. Chunking divides documents into searchable pieces. Overlap preserves context."
for strategy in ("fixed", "recursive", "sentence"):
    parts = split_text(sample, chunk_size=60, overlap=10, strategy=strategy)
    print(f"\\n{strategy}: {len(parts)} chunks")
    for i, part in enumerate(parts, 1):
        print(i, part)
