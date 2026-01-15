import os
import shutil
from fastapi import APIRouter, HTTPException
from typing import Dict, Any

router = APIRouter()

VIDEOS_DIR = "uploads/videos"
SCENES_DIR = "uploads/scenes"

@router.delete("/clear")
async def clear_library() -> Dict[str, Any]:
    """Delete all uploaded videos and scenes"""
    deleted = {"videos": 0, "scenes": 0}
    
    try:
        if os.path.exists(VIDEOS_DIR):
            for item in os.listdir(VIDEOS_DIR):
                item_path = os.path.join(VIDEOS_DIR, item)
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                else:
                    os.remove(item_path)
                deleted["videos"] += 1
        
        if os.path.exists(SCENES_DIR):
            for item in os.listdir(SCENES_DIR):
                item_path = os.path.join(SCENES_DIR, item)
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                else:
                    os.remove(item_path)
                deleted["scenes"] += 1
        
        os.makedirs(VIDEOS_DIR, exist_ok=True)
        os.makedirs(SCENES_DIR, exist_ok=True)
        
        return {
            "message": "Library cleared successfully",
            "deleted": deleted,
            "status": "clean"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear library: {str(e)}")

@router.delete("/video/{video_id}")
async def delete_video(video_id: str) -> Dict[str, str]:
    """Delete a specific video and its scenes"""
    video_dir = os.path.join(VIDEOS_DIR, video_id)
    scenes_dir = os.path.join(SCENES_DIR, video_id)
    
    deleted = []
    
    if os.path.exists(video_dir):
        shutil.rmtree(video_dir)
        deleted.append(f"videos/{video_id}")
    
    if os.path.exists(scenes_dir):
        shutil.rmtree(scenes_dir)
        deleted.append(f"scenes/{video_id}")
    
    if not deleted:
        raise HTTPException(status_code=404, detail="Video not found")
    
    return {
        "message": "Video deleted",
        "deleted": ", ".join(deleted)
    }

@router.get("/stats")
async def get_library_stats() -> Dict[str, Any]:
    """Get library statistics"""
    videos_count = 0
    scenes_count = 0
    
    if os.path.exists(VIDEOS_DIR):
        videos_count = len([d for d in os.listdir(VIDEOS_DIR) if os.path.isdir(os.path.join(VIDEOS_DIR, d))])
    
    if os.path.exists(SCENES_DIR):
        scenes_count = len([f for f in os.listdir(SCENES_DIR) if f.endswith('.jpg')])
    
    return {
        "total_videos": videos_count,
        "total_scenes": scenes_count,
        "storage_used": "0 MB"
    }
