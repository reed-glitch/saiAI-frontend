from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.search_service import SearchService
from app.core.dependencies import get_current_user
from typing import List, Dict

router = APIRouter()

@router.get("/")
async def search_content(
    q: str = Query(..., description="Search query"),
    limit: int = Query(20, ge=1, le=100),
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Search videos and scenes by query."""
    search_service = SearchService(db)
    
    try:
        # TODO: Get actual user ID from current_user
        user_id = 1  # Temporary user ID
        
        results = search_service.search_videos(q, user_id, limit)
        
        return {
            "query": q,
            "total_results": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@router.get("/time")
async def search_by_time(
    start_time: float = Query(..., description="Start time in seconds"),
    end_time: float = Query(..., description="End time in seconds"),
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Search scenes within a time range."""
    search_service = SearchService(db)
    
    try:
        # TODO: Get actual user ID from current_user
        user_id = 1  # Temporary user ID
        
        scenes = search_service.search_by_time_range(user_id, start_time, end_time)
        
        return {
            "start_time": start_time,
            "end_time": end_time,
            "total_scenes": len(scenes),
            "scenes": [
                {
                    "id": scene.id,
                    "video_id": scene.video_id,
                    "description": scene.description,
                    "start_time": scene.start_time,
                    "end_time": scene.end_time,
                    "tags": scene.tags
                } for scene in scenes
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Time search failed: {str(e)}")

@router.get("/similar/{scene_id}")
async def search_similar_scenes(
    scene_id: int,
    limit: int = Query(10, ge=1, le=50),
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Find scenes similar to a given scene."""
    search_service = SearchService(db)
    
    try:
        # TODO: Get actual user ID from current_user
        user_id = 1  # Temporary user ID
        
        scenes = search_service.search_similar_scenes(scene_id, user_id, limit)
        
        return {
            "scene_id": scene_id,
            "similar_scenes": len(scenes),
            "scenes": [
                {
                    "id": scene.id,
                    "video_id": scene.video_id,
                    "description": scene.description,
                    "start_time": scene.start_time,
                    "end_time": scene.end_time,
                    "tags": scene.tags
                } for scene in scenes
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Similarity search failed: {str(e)}")

@router.get("/all")
async def get_all_content(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all videos and scenes for the user."""
    search_service = SearchService(db)
    
    try:
        # TODO: Get actual user ID from current_user
        user_id = 1  # Temporary user ID
        
        content = search_service.get_all_content(user_id, skip, limit)
        
        return {
            "videos": content["videos"],
            "scenes": content["scenes"],
            "total_videos": len(content["videos"]),
            "total_scenes": len(content["scenes"])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Content retrieval failed: {str(e)}")