from pydantic import BaseModel, Field

class ChunkRequest(BaseModel):
    text: str
    chunk_size: int = Field(default=700, ge=100, le=5000)
    overlap: int = Field(default=100, ge=0, le=1000)
    strategy: str = "recursive"

class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=4, ge=1, le=20)

class RagRequest(SearchRequest):
    document_id: int | None = None
