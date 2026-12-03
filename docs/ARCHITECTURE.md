# Architecture

Browser (React/Vite) -> FastAPI REST API -> extraction/chunking -> Sentence Transformers embeddings
-> persistent ChromaDB collection -> semantic retrieval -> optional Ollama/OpenAI generation.

SQLite is the default relational metadata store to make first-run setup easy. SQLAlchemy models can
be moved to PostgreSQL by changing DATABASE_URL. The vector store keeps vectors; SQL stores document
metadata and extracted text. Never expose provider secrets to the browser.

## Roadmap mapping
- Working starter: document upload, text extraction, chunk preview, local embeddings, Chroma indexing,
  retrieval, optional Ollama/OpenAI generation, basic dashboard.
- Follow-on work: secure user authentication and tenant isolation, PostgreSQL/Alembic migrations,
  conversation persistence, FAISS selection UI, LangChain/LlamaIndex parity, advanced retrieval,
  evaluation datasets and metrics, quizzes/progress, deployment hardening.
