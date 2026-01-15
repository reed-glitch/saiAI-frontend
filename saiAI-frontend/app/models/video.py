from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Video(Base):
    __tablename__ = "videos"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    duration = Column(Float)  # in seconds
    file_size = Column(Integer)  # in bytes
    resolution = Column(String)  # e.g., "1920x1080"
    fps = Column(Float)
    user_id = Column(Integer, nullable=False)
    status = Column(String, default="uploaded")  # uploaded, processing, ready, error
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    scenes = relationship("Scene", back_populates="video", cascade="all, delete-orphan")