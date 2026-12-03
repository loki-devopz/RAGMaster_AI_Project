# RAGMaster AI

A beginner-friendly RAG learning platform starter with a React/Vite frontend and FastAPI backend.
This ZIP includes a working Phase 1 foundation plus runnable starter implementations for document upload,
chunking, embeddings, ChromaDB/FAISS indexing, semantic retrieval, and a grounded basic RAG endpoint.
Advanced integrations (Ollama/OpenAI, LangChain, LlamaIndex, PostgreSQL, evaluation) are modular extension
points; they are not falsely represented as fully configured production features.

## Requirements
- Windows 10/11
- Python 3.11 (recommended)
- Node.js 20 LTS or newer
- Git (optional)
- PostgreSQL 15+ (optional for this starter; SQLite is the zero-setup default)
- Ollama (optional, for local LLM answers)

## 1. Extract and open
Extract `RAGMaster_AI_Project.zip`, then open the `ragmaster-ai` folder in VS Code.
Open PowerShell in that folder.

## 2. Backend setup (PowerShell)
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
If `py -3.11` is unavailable, install Python 3.11 and tick **Add Python to PATH**.
If PowerShell blocks activation, run this once in the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```
Backend API: http://127.0.0.1:8000
Swagger docs: http://127.0.0.1:8000/docs
Health: http://127.0.0.1:8000/health

## 3. Frontend setup (open a SECOND PowerShell window)
From the project root:
```powershell
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite (normally http://localhost:5173).

## 4. Quick test
1. Open the frontend.
2. Choose a `.txt`, `.pdf`, or `.docx` file and upload it.
3. Go to Chunk Preview to generate chunks.
4. Use Semantic Search to retrieve relevant passages.
5. The RAG answer endpoint uses Ollama if configured; without an LLM it returns a transparent context preview rather than inventing an answer.

API test:
```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

## Optional Ollama
Install Ollama from https://ollama.com, then:
```powershell
ollama pull llama3.2:1b
ollama serve
```
Set in `backend/.env`:
```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:1b
```
Restart backend. Smaller models need less RAM, but performance varies by machine.

## Optional OpenAI
Set `LLM_PROVIDER=openai` and `OPENAI_API_KEY` in `backend/.env`. Never put API keys in frontend files.

## Optional PostgreSQL
The starter uses SQLite by default so it runs without installing a database server. To use PostgreSQL, set `DATABASE_URL` in `backend/.env`, for example:
`postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/ragmaster`
Create the database first. The SQLAlchemy starter tables are created on startup; production deployments should use Alembic migrations.

## Common commands
```powershell
# backend tests (from backend with venv active)
pytest -q

# frontend production build (from frontend)
npm run build

# stop either server
Ctrl+C
```

## Project map
- `frontend/` React + Vite user interface
- `backend/app/` FastAPI routes, services and RAG components
- `backend/storage/` uploaded documents and local vector data (created automatically)
- `standalone_labs/` small learning exercises
- `docs/` architecture and learning roadmap

## Important scope note
This is a runnable educational starter, not a production-complete implementation of every feature in the original 16-phase specification.
Authentication, multi-user authorization, full PostgreSQL/Alembic migrations, streaming, comprehensive evaluation,
advanced RAG methods, and complete LangChain/LlamaIndex parity require further implementation and testing before deployment.
