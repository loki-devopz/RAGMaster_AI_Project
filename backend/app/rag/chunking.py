import re

def split_text(text: str, chunk_size: int = 700, overlap: int = 100, strategy: str = "recursive"):
    if not text.strip():
        return []
    if chunk_size < 1 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > 0 and 0 <= overlap < chunk_size")
    if strategy == "sentence":
        units = re.split(r"(?<=[.!?])\s+", text.strip())
        chunks, current = [], ""
        for unit in units:
            candidate = (current + " " + unit).strip()
            if len(candidate) > chunk_size and current:
                chunks.append(current)
                current = unit
            else:
                current = candidate
        if current:
            chunks.append(current)
        return chunks
    # Fixed-size and recursive fallback: prefer paragraph/sentence boundaries near the target.
    chunks, start = [], 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text) and strategy == "recursive":
            boundary = max(text.rfind("\n", start, end), text.rfind(". ", start, end))
            if boundary > start + chunk_size * 0.55:
                end = boundary + 1
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks
