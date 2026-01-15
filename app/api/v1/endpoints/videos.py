from fastapi import APIRouter, HTTPException, UploadFile, File, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.video_service import VideoService
from app.schemas.video import VideoResponse, VideoUploadResponse
from app.core.dependencies import get_current_user
from typing import List, Optional, Dict, Any
import os

router = APIRouter()

@router.post("/upload", response_model=VideoUploadResponse)
async def upload_video(
    file: UploadFile = File(...),
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload a video file. Scenes will be automatically extracted."""
    video_service = VideoService(db)
    
    try:
        user_id = 1  # Temporary user ID
        video = await video_service.upload_video(file, user_id)
        
        return VideoUploadResponse(
            id=video.id,
            title=video.title,
            filename=video.filename,
            status=video.status,
            duration=video.duration,
            resolution=video.resolution,
            message="Video uploaded successfully. Scene extraction in progress..."
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/", response_model=List[Dict])
async def get_user_videos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all videos for the current user."""
    video_service = VideoService(db)
    user_id = 1  # Temporary user ID
    
    videos = video_service.get_user_videos(user_id, skip=skip, limit=limit)
    
    return [{
        "id": v.id,
        "title": v.title,
        "duration": v.duration,
        "duration_formatted": v.duration_formatted,
        "resolution": v.resolution,
        "status": v.status,
        "scenes_count": v.scenes_count,
        "created_at": v.created_at.isoformat() if v.created_at else None
    } for v in videos]

@router.get("/{video_id}", response_model=Dict)
async def get_video(
    video_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get video details with all scenes."""
    video_service = VideoService(db)
    user_id = 1  # Temporary user ID
    
    video = video_service.get_video_with_scenes(video_id, user_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    return video

@router.get("/{video_id}/scenes")
async def get_video_scenes(
    video_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all scenes for a video."""
    video_service = VideoService(db)
    user_id = 1  # Temporary user ID
    
    video = video_service.get_video_by_id(video_id, user_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    scenes = video_service.get_video_scenes(video_id, user_id)
    
    return {
        "video_id": video_id,
        "video_title": video.title,
        "total_scenes": len(scenes),
        "scenes": [{
            "id": s.id,
            "start_time": s.start_time,
            "end_time": s.end_time,
            "timestamp": s.start_time,
            "timestamp_formatted": f"{int(s.start_time // 60):02d}:{int(s.start_time % 60):02d}",
            "description": s.description
        } for s in scenes]
    }

@router.get("/{video_id}/status")
async def get_video_status(
    video_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get video processing status."""
    video_service = VideoService(db)
    user_id = 1  # Temporary user ID
    
    video = video_service.get_video_by_id(video_id, user_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    scenes_count = db.query(lambda: None).filter(Scene.video_id == video_id).count() if False else 0
    
    return {
        "video_id": video_id,
        "status": video.status,
        "scenes_extracted": video.scenes_count,
        "processing_progress": 100 if video.status == "ready" else (50 if video.status == "processing" else 0),
        "message": {
            "processing": "Extracting scenes from video...",
            "ready": f"Video ready with {video.scenes_count} scenes",
            "error": "Error processing video"
        }.get(video.status, "Unknown status")
    }

@router.delete("/{video_id}")
async def delete_video(
    video_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a video and all its scenes."""
    video_service = VideoService(db)
    user_id = 1  # Temporary user ID
    
    success = video_service.delete_video(video_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Video not found")
    
    return {"message": "Video deleted successfully"}

# Import Scene for the query above (will be fixed at runtime)
from app.models.scene import Scene