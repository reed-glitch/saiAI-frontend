from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Simple settings without complex dependencies
class SimpleSettings:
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

settings = SimpleSettings()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="saiAI Video Scene Search API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Simple routes for now
@app.get("/")
async def root():
    """saiAI API Root Endpoint"""
    return {
        "message": "saiAI Video Scene Search API",
        "tagline": "Find every frame, instantly",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
        "brand": "saiAI"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "saiAI",
        "version": "1.0.0",
        "timestamp": "2024-01-14T00:00:00Z"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )