from typing import Optional

class Settings:
    def __init__(self):
        self.DATABASE_URL = "sqlite:///./saiai.db"
        self.TEST_DATABASE_URL = "sqlite:///./saiai_test.db"
        self.REDIS_URL = "redis://localhost:6379/0"
        self.SECRET_KEY = "your-super-secret-key-here-change-in-production"
        self.ALGORITHM = "HS256"
        self.ACCESS_TOKEN_EXPIRE_MINUTES = 30
        self.MAX_FILE_SIZE = 104857600
        self.UPLOAD_DIR = "./uploads/videos"
        self.API_V1_STR = "/api/v1"
        self.PROJECT_NAME = "SAIAI Backend"

settings = Settings()