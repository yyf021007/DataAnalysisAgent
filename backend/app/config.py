import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)


class Settings(BaseSettings):
    DASHSCOPE_API_KEY: str = ""
    DATABASE_URL: str = "sqlite:///./data/sample.db"
    SECRET_KEY: str = "your_secret_key_here"
    DEBUG: bool = True
    
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    
    PROJECT_NAME: str = "NL2SQL Agent API"
    VERSION: str = "1.0.0"
    
    @property
    def database_path(self) -> str:
        if self.DATABASE_URL.startswith("sqlite:///"):
            return self.DATABASE_URL.replace("sqlite:///", "")
        return self.DATABASE_URL

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
