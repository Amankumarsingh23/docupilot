from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    ANTHROPIC_API_KEY: str = ""
    ENVIRONMENT: str = "development"
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    MAX_UPLOAD_MB: int = 20
    CHUNK_SIZE: int = 500        # characters per chunk
    CHUNK_OVERLAP: int = 50      # overlap between chunks
    TOP_K_RESULTS: int = 4       # chunks returned per query

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
