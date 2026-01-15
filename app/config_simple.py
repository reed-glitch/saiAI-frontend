from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./saiai.db"
    TEST_DATABASE_URL: str = "sqlite:///./saiai_test.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    SECRET_KEY: str = "your-super-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    MAX_FILE_SIZE: int = 104857600
    UPLOAD_DIR: str = "./uploads/videos"
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "SAIAI Backend"
    
    class Config:
        env_file = ".env"

settings = Settings()