from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Database
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "bedtime_story"
    DB_USER: str = "root"
    DB_PASSWORD: str = ""

    # Security
    PIN_CODE: str = "000000"
    SECRET_KEY: str = "change-me"

    # File storage
    MEDIA_DIR: str = "./media"
    MAX_AUDIO_SIZE_MB: int = 200
    MAX_IMAGE_SIZE_MB: int = 5

    # Ports
    BACKEND_PORT: int = 8000
    FRONTEND_PORT: int = 5173

    # AI
    AI_PROVIDER: str = "deepseek"
    DEEPSEEK_API_KEY: str = ""
    CLAUDE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    AI_MAX_TOKENS: int = 2000
    AI_TEMPERATURE: float = 0.8
    AI_SYSTEM_PROMPT_EXTRA: str = ""

    # Docker DB (only used in docker-compose)
    MYSQL_DATABASE: str = "bedtime_story"
    MYSQL_ROOT_PASSWORD: str = ""

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            f"?charset=utf8mb4"
        )

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        return (
            f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            f"?charset=utf8mb4"
        )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
