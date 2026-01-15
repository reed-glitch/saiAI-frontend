from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./saiai.db"
    TEST_DATABASE_URL: str = "sqlite:///./saiai_test.db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Security
    SECRET_KEY: str = "your-super-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # File Upload
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    UPLOAD_DIR: str = "./uploads/videos"
    
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "saiAI Backend"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()