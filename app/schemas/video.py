from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class VideoBase(BaseModel):
    title: str

class VideoCreate(VideoBase):
    pass

class VideoResponse(BaseModel):
    id: int
    title: str
    filename: str
    file_path: str
    duration: Optional[float] = None
    file_size: int
    resolution: Optional[str] = None
    fps: Optional[float] = None
    status: str
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

class VideoUploadResponse(BaseModel):
    id: int
    title: str
    filename: str
    status: str
    duration: Optional[float] = None
    resolution: Optional[str] = None
    message: str