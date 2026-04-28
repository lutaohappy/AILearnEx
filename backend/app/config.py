from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra_ignore_empty=True)

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./ailearnex.db"

    # Auth
    SECRET_KEY: str = "ailearnex-change-this-in-production-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # File storage
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = 500
    ALLOWED_VIDEO_TYPES: List[str] = [".mp4", ".avi", ".mov", ".mkv", ".webm"]
    ALLOWED_DOC_TYPES: List[str] = [".ppt", ".pptx", ".pdf", ".doc", ".docx", ".jpg", ".jpeg", ".png", ".gif"]

    # CORS
    CORS_ORIGINS: List[str] = ["*"]

    # Server
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 5000


settings = Settings()
