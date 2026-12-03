from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./ragmaster.db"
    upload_dir: str = "./storage/uploads"
    max_upload_mb: int = 20
    llm_provider: str = "none"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:1b"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    vector_store: str = "chroma"
    secret_key: str = "development-only-change-this-secret"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
