from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    ollama_base_url: str
    embed_model: str
    chat_model: str
    vector_store_path: Path
    session_secret_key: str
    api_key: str
    environment: str = "development"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def resolved_vector_store_path(self) -> Path:
        if self.vector_store_path.is_absolute():
            return self.vector_store_path

        return PROJECT_ROOT / self.vector_store_path

settings = Settings()