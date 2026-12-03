from pathlib import Path
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.core.config import settings
from app.database import Base, engine, get_db
from app.models import Document
from app.schemas import ChunkRequest, SearchRequest, RagRequest
from app.services.extract import extract_text
from app.rag.chunking import split_text
from app.rag.embeddings import embed
from app.rag.vectorstores import add_chroma, search_chroma

Base.metadata.create_all(bind=engine)
upload_dir = Path(settings.upload_dir)
upload_dir.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="RAGMaster AI API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health():
    return {"status":"ok", "service":"RAGMaster AI API"}

@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".txt", ".pdf", ".docx"}:
        raise HTTPException(400, "Only TXT, PDF and DOCX files are supported.")
    data = await file.read()
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File exceeds {settings.max_upload_mb} MB limit.")
    safe_name = f"{uuid.uuid4().hex}{suffix}"
    destination = upload_dir / safe_name
    destination.write_bytes(data)
    try:
        content = extract_text(str(destination))
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(400, f"Could not extract document text: {exc}")
    doc = Document(filename=Path(file.filename or safe_name).name, stored_path=str(destination), extracted_text=content)
    db.add(doc); db.commit(); db.refresh(doc)
    return {"id":doc.id, "filename":doc.filename, "characters":len(content), "preview":content[:500]}

@app.get("/api/documents")
def list_documents(db: Session = Depends(get_db)):
    return [{"id":d.id,"filename":d.filename,"characters":len(d.extracted_text or "")} for d in db.query(Document).order_by(Document.id.desc()).all()]

@app.get("/api/documents/{document_id}")
def get_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc: raise HTTPException(404, "Document not found")
    return {"id":doc.id,"filename":doc.filename,"text":doc.extracted_text}

@app.delete("/api/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc: raise HTTPException(404, "Document not found")
    Path(doc.stored_path).unlink(missing_ok=True)
    db.delete(doc); db.commit()
    return {"deleted":document_id}

@app.post("/api/chunking/preview")
def chunk_preview(request: ChunkRequest):
    if request.overlap >= request.chunk_size:
        raise HTTPException(400, "Overlap must be smaller than chunk size.")
    try: chunks = split_text(request.text, request.chunk_size, request.overlap, request.strategy)
    except ValueError as exc: raise HTTPException(400, str(exc))
    return {"count":len(chunks),"chunks":[{"index":i,"text":c} for i,c in enumerate(chunks)]}

@app.get("/api/documents/{document_id}/chunks")
def document_chunks(document_id: int, chunk_size: int = 700, overlap: int = 100, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc: raise HTTPException(404, "Document not found")
    chunks = split_text(doc.extracted_text, chunk_size, overlap)
    return {"count":len(chunks),"chunks":chunks}

@app.post("/api/embeddings/generate")
def generate_embeddings(texts: list[str]):
    if not texts or len(texts) > 32: raise HTTPException(400, "Send 1 to 32 text items.")
    vectors = embed(texts)
    return {"dimensions":len(vectors[0]),"vectors":[v[:12] for v in vectors],"count":len(vectors)}

@app.post("/api/embeddings/compare")
def compare_embeddings(payload: dict):
    texts = payload.get("texts", [])
    if len(texts) != 2: raise HTTPException(400, "Provide exactly two texts.")
    from app.rag.embeddings import cosine_similarity
    vectors = embed(texts)
    return {"cosine_similarity":cosine_similarity(vectors[0],vectors[1]),"dimensions":len(vectors[0])}

@app.post("/api/vectors/index")
def index_document(payload: dict, db: Session = Depends(get_db)):
    doc = db.get(Document, int(payload.get("document_id",0)))
    if not doc: raise HTTPException(404, "Document not found")
    chunks = split_text(doc.extracted_text, int(payload.get("chunk_size",700)), int(payload.get("overlap",100)))
    if not chunks: raise HTTPException(400, "No extractable text found.")
    vectors = embed(chunks)
    metadata = [{"document_id":doc.id,"filename":doc.filename,"chunk_index":i} for i in range(len(chunks))]
    count = add_chroma(chunks,vectors,metadata)
    return {"indexed":count,"vector_store":"ChromaDB","document_id":doc.id}

@app.post("/api/vectors/search")
@app.post("/api/retrieval/search")
def vector_search(request: SearchRequest):
    vector = embed([request.query])[0]
    try: rows = search_chroma(vector,request.top_k)
    except Exception as exc: raise HTTPException(400, f"Vector search failed. Index a document first. Details: {exc}")
    return {"results":rows,"count":len(rows),"score_note":"Chroma distance: lower is closer; it is not a probability."}

@app.post("/api/rag/query")
async def rag_query(request: RagRequest):
    vector = embed([request.query])[0]
    rows = search_chroma(vector,request.top_k,request.document_id)
    from app.rag.generation import answer_with_context
    answer, provider = await answer_with_context(request.query,[r["text"] for r in rows])
    return {"answer":answer,"provider":provider,"sources":[{"filename":r["metadata"].get("filename"),"chunk_index":r["metadata"].get("chunk_index"),"text":r["text"],"distance":r.get("distance")} for r in rows]}

@app.get("/api/dashboard/summary")
def dashboard(db: Session = Depends(get_db)):
    return {"documents":db.query(Document).count(),"modules":["Document Intelligence","Chunking","Embeddings","Vector Search","Basic RAG"]}
