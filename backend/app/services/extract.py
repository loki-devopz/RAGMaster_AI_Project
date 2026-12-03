from pathlib import Path
from pypdf import PdfReader
from docx import Document as DocxDocument

def extract_text(path: str) -> str:
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".txt":
        return p.read_text(encoding="utf-8", errors="replace")
    if suffix == ".pdf":
        reader = PdfReader(str(p))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == ".docx":
        doc = DocxDocument(str(p))
        return "\n".join(paragraph.text for paragraph in doc.paragraphs)
    raise ValueError("Supported formats: .txt, .pdf, .docx")
