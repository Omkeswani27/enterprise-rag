"""Application configuration."""
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Enterprise RAG"
    openai_api_key: str
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    llm_model: str = "gpt-4o-mini"
    vector_db_path: str = "../vectordb"
    pdf_dir: str = "../data/pdfs"
    csv_dir: str = "../data/csv"
    logs_dir: str = "../data/logs"
    roles_file: str = "../data/user_roles.json"
    chunk_size: int = 800
    chunk_overlap: int = 100
    retrieval_top_k: int = 5
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    use_reranker: bool = True
    audit_db: str = "audit.db"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()