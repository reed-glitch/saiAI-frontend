from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class SceneBase(BaseModel):
    description: str

class SceneCreate(SceneBase):
    video_id: int
    start_time: float
    end_time: float

class SceneResponse(BaseModel):
    id: int
    video_id: int
    start_time: float
    end_time: float
    start_frame: int
    end_frame: int
    description: str
    tags: Optional[str] = None
    thumbnail_path: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

class SceneDetectionResponse(BaseModel):
    video_id: int
    scenes_detected: int
    message: str
    scenes: list