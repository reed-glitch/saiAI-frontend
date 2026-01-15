#!/usr/bin/env python3
"""
saiAI Backend Startup Script
Run this script to start the saiAI video scene search engine.
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent
sys.path.insert(0, str(app_dir))

def main():
    """Start the saiAI FastAPI application."""
    print("🚀 Starting saiAI Video Scene Search Engine...")
    print("📍 API Documentation: http://localhost:8000/docs")
    print("🔍 ReDoc Documentation: http://localhost:8000/redoc")
    print("❤️  Health Check: http://localhost:8000/health")
    print("🌟 saiAI - Find every frame, instantly")
    print("-" * 50)
    
    # Start the FastAPI application
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()