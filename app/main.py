from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.api.v1.endpoints import auth, search, ai_search_simple, standalone_ai, video_upload, video_search, library_clear
import os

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
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:8080", "http://127.0.0.1:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory if it doesn't exist
os.makedirs("uploads", exist_ok=True)
os.makedirs("uploads/videos", exist_ok=True)
os.makedirs("uploads/thumbnails", exist_ok=True)

# Mount static files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include API v1 routes
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(search.router, prefix="/api/v1/search", tags=["search"])
app.include_router(ai_search_simple.router, prefix="/api/v1/advanced", tags=["advanced_search"])
app.include_router(standalone_ai.router, prefix="/api/v1/ai", tags=["standalone_ai"])
app.include_router(video_upload.router, prefix="/api/v1/videos", tags=["video_upload"])
app.include_router(video_search.router, prefix="/api/v1/library", tags=["video_search"])
app.include_router(library_clear.router, prefix="/api/v1/library", tags=["library"])

@app.get("/")
async def root():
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