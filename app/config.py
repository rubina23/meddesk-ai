from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "MedDesk AI"
    APP_ENV: str = "development"
    API_V1_PREFIX: str = "/api/v1"

    SECRET_KEY: str = Field(..., min_length=16)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60, gt=0)
    DATABASE_URL: str = Field(..., min_length=10)

    LLM_PROVIDER: str = "groq"
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "llama-3.3-70b-versatile"
    LLM_BASE_URL: str = ""

    EMBEDDING_BASE_URL: str = "https://generativelanguage.googleapis.com/v1beta/openai"
    EMBEDDING_API_KEY: str = ""
    EMBEDDING_MODEL: str = "gemini-embedding-001"
    EMBEDDING_DIM: int = 384

    # EMBEDDING_BASE_URL: str = "http://localhost:8080"
    # EMBEDDING_API_KEY : str = "" #gemii key
    # EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
    # EMBEDDING_DIM: int = 384

    @field_validator("SECRET_KEY")
    @classmethod
    def check_secret_key(cls, value: str) -> str:
        weak_values = {"", "secret", "changeme", "replace-with-a-long-random-secret-key"}
        if value.strip().lower() in weak_values:
            raise ValueError("SECRET_KEY is missing or uses a placeholder value.")
        return value


settings = Settings()
