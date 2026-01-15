#!/usr/bin/env python3
"""
saiAI Backend Simple Startup Script
Run this script to start the saiAI video scene search engine.
"""

import os
import sys
import uvicorn

def main():
    """Start the saiAI FastAPI application."""
    print("🚀 Starting saiAI Video Scene Search Engine...")
    print("📍 API Documentation: http://localhost:8000/docs")
    print("🔍 ReDoc Documentation: http://localhost:8000/redoc")
    print("❤️ Health Check: http://localhost:8000/health")
    print("🌟 saiAI - Find every frame, instantly")
    print("-" * 50)
    
    # Start FastAPI application
    uvicorn.run(
        "app.main_simple:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()