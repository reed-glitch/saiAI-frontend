from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.scene_service import SceneService
from app.schemas.scene import SceneResponse, SceneDetectionResponse
from app.core.dependencies import get_current_user
from typing import List

router = APIRouter()

@router.post("/detect/{video_id}", response_model=SceneDetectionResponse)
async def detect_scenes(
    video_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Detect scenes in a video."""
    scene_service = SceneService(db)
    
    try:
        scenes = scene_service.detect_scenes(video_id)
        
        return SceneDetectionResponse(
            video_id=video_id,
            scenes_detected=len(scenes),
            message=f"Successfully detected {len(scenes)} scenes",
            scenes=[{
                "id": scene.id,
                "start_time": scene.start_time,
                "end_time": scene.end_time,
                "description": scene.description
            } for scene in scenes]
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scene detection failed: {str(e)}")

@router.get("/video/{video_id}", response_model=List[SceneResponse])
async def get_video_scenes(
    video_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all scenes for a video."""
    scene_service = SceneService(db)
    
    try:
        scenes = scene_service.get_video_scenes(video_id)
        return scenes
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get scenes: {str(e)}")

@router.get("/{scene_id}", response_model=SceneResponse)
async def get_scene(
    scene_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific scene by ID."""
    scene_service = SceneService(db)
    
    try:
        scene = scene_service.get_scene_by_id(scene_id)
        return scene
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get scene: {str(e)}")