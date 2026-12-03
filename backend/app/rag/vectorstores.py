from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "storage" / "vectors"
ROOT.mkdir(parents=True, exist_ok=True)

def add_chroma(texts, embeddings, metadatas):
    import chromadb
    client = chromadb.PersistentClient(path=str(ROOT / "chroma"))
    collection = client.get_or_create_collection("ragmaster_documents")
    ids = [str(m["document_id"]) + "_" + str(m["chunk_index"]) for m in metadatas]
    collection.upsert(ids=ids, documents=texts, embeddings=embeddings, metadatas=metadatas)
    return len(ids)

def search_chroma(query_embedding, top_k=4, document_id=None):
    import chromadb
    client = chromadb.PersistentClient(path=str(ROOT / "chroma"))
    collection = client.get_or_create_collection("ragmaster_documents")
    where = {"document_id": document_id} if document_id is not None else None
    result = collection.query(query_embeddings=[query_embedding], n_results=top_k, where=where)
    rows = []
    for i, doc in enumerate((result.get("documents") or [[]])[0]):
        distance = (result.get("distances") or [[]])[0][i]
        meta = (result.get("metadatas") or [[]])[0][i] or {}
        rows.append({"text": doc, "metadata": meta, "distance": float(distance)})
    return rows

def add_faiss(texts, embeddings, metadatas):
    import faiss
    path = ROOT / "faiss"
    path.mkdir(exist_ok=True)
    vec = np.asarray(embeddings, dtype="float32")
    index = faiss.IndexFlatIP(vec.shape[1])
    index.add(vec)
    faiss.write_index(index, str(path / "index.bin"))
    (path / "records.json").write_text(json.dumps([{"text": t, "metadata": m} for t,m in zip(texts,metadatas)]), encoding="utf-8")
    return len(texts)

def search_faiss(query_embedding, top_k=4):
    import faiss
    path = ROOT / "faiss"
    index = faiss.read_index(str(path / "index.bin"))
    records = json.loads((path / "records.json").read_text(encoding="utf-8"))
    scores, ids = index.search(np.asarray([query_embedding], dtype="float32"), top_k)
    return [{"text": records[int(i)]["text"], "metadata": records[int(i)]["metadata"], "similarity": float(s)}
            for s,i in zip(scores[0], ids[0]) if i >= 0]
