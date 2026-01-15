import os
import uuid
import asyncio
from sqlalchemy.orm import Session
from fastapi import UploadFile, HTTPException
from app.models.video import Video
from app.models.scene import Scene
from app.utils.video_processor import VideoProcessor
from app.utils.scene_detector import SceneDetector, VideoMetadata
from app.config import settings
from typing import Optional, Dict, Any, List

class VideoService:
    def __init__(self, db: Session):
        self.db = db
    
    async def upload_video(self, file: UploadFile, user_id: int) -> Video:
        """Upload and process video file with scene extraction"""
        
        # Validate file type
        allowed_types = ['video/mp4', 'video/mpeg', 'video/quicktime', 'video/x-msvideo', 
                        'video/webm', 'video/x-matroska', 'video/mkv']
        
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported video format: {file.content_type}. Allowed: MP4, AVI, MKV, WebM, MOV"
            )
        
        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1] or '.mp4'
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(settings.UPLOAD_DIR, "videos", unique_filename)
        
        # Ensure upload directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        os.makedirs(os.path.join(settings.UPLOAD_DIR, "thumbnails"), exist_ok=True)
        
        # Save file
        print(f"Uploading video: {file.filename}")
        content = await file.read()
        with open(file_path, "wb") as buffer:
            buffer.write(content)
        
        file_size = len(content)
        print(f"Saved video: {file_path} ({file_size / (1024*1024):.2f} MB)")
        
        # Extract metadata
        try:
            metadata = VideoMetadata.extract(file_path)
            if "error" in metadata:
                raise Exception(metadata["error"])
        except Exception as e:
            # Clean up file if metadata extraction fails
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(status_code=400, detail=f"Invalid video file: {str(e)}")
        
        # Create video record
        db_video = Video(
            title=file.filename,
            filename=unique_filename,
            file_path=file_path,
            duration=metadata["duration"],
            duration_formatted=metadata.get("duration_formatted", "00:00"),
            file_size=file_size,
            resolution=metadata["resolution"],
            fps=metadata["fps"],
            width=metadata["width"],
            height=metadata["height"],
            user_id=user_id,
            status="processing"
        )
        
        self.db.add(db_video)
        self.db.commit()
        self.db.refresh(db_video)
        
        print(f"Created video record: ID={db_video.id}")
        
        # Process video in background
        asyncio.create_task(self._process_video(db_video.id))
        
        return db_video
    
    async def _process_video(self, video_id: int):
        """Process video: extract scenes and thumbnails"""
        try:
            video = self.db.query(Video).filter(Video.id == video_id).first()
            if not video:
                return
            
            print(f"Processing video: {video.title}")
            
            # Extract scenes
            thumbnail_dir = os.path.join(settings.UPLOAD_DIR, "thumbnails", str(video_id))
            os.makedirs(thumbnail_dir, exist_ok=True)
            
            detector = SceneDetector(threshold=30.0, min_scene_length=0.5)
            scenes = detector.detect_scenes(video.file_path, thumbnail_dir)
            
            if "error" in scenes[0] if scenes else True:
                # If scene detection failed, extract keyframes
                print("Scene detection failed, extracting keyframes...")
                processor = VideoProcessor(video.file_path)
                frames = processor.extract_frames(interval_seconds=10)
                
                for i, (timestamp, frame) in enumerate(frames):
                    thumbnail_path = os.path.join(thumbnail_dir, f"scene_{i+1:04d}.jpg")
                    processor.save_frame(frame, thumbnail_path)
                    
                    scene = Scene(
                        video_id=video.id,
                        start_time=timestamp,
                        end_time=timestamp + 10,
                        thumbnail_path=thumbnail_path,
                        description=f"Frame at {processor._format_timestamp(timestamp)}"
                    )
                    self.db.add(scene)
            else:
                # Save detected scenes
                for scene_data in scenes:
                    scene = Scene(
                        video_id=video.id,
                        start_time=scene_data["start_time"],
                        end_time=scene_data["end_time"],
                        thumbnail_path=scene_data["thumbnail_path"],
                        description=f"Scene {scene_data['id']} at {scene_data['timestamp']}",
                        confidence=scene_data.get("confidence", 0.8)
                    )
                    self.db.add(scene)
            
            # Update video status
            video.status = "ready"
            video.scenes_count = len(scenes)
            self.db.commit()
            
            print(f"Video processed: {video.title} - {len(scenes)} scenes extracted")
            
        except Exception as e:
            print(f"Error processing video {video_id}: {str(e)}")
            video = self.db.query(Video).filter(Video.id == video_id).first()
            if video:
                video.status = "error"
                self.db.commit()
    
    def get_user_videos(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Video]:
        """Get all videos for user"""
        return self.db.query(Video).filter(
            Video.user_id == user_id
        ).order_by(Video.created_at.desc()).offset(skip).limit(limit).all()
    
    def get_video_by_id(self, video_id: int, user_id: int) -> Optional[Video]:
        """Get video by ID"""
        return self.db.query(Video).filter(
            Video.id == video_id,
            Video.user_id == user_id
        ).first()
    
    def get_video_scenes(self, video_id: int, user_id: int) -> List[Scene]:
        """Get all scenes for a video"""
        video = self.get_video_by_id(video_id, user_id)
        if not video:
            return []
        return self.db.query(Scene).filter(Scene.video_id == video_id).all()
    
    def get_video_with_scenes(self, video_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        """Get video with all its scenes"""
        video = self.get_video_by_id(video_id, user_id)
        if not video:
            return None
        
        scenes = self.get_video_scenes(video_id, user_id)
        
        return {
            "id": video.id,
            "title": video.title,
            "filename": video.filename,
            "duration": video.duration,
            "duration_formatted": video.duration_formatted,
            "resolution": video.resolution,
            "fps": video.fps,
            "status": video.status,
            "scenes_count": len(scenes),
            "created_at": video.created_at,
            "scenes": [{
                "id": s.id,
                "start_time": s.start_time,
                "end_time": s.end_time,
                "thumbnail_path": s.thumbnail_path,
                "timestamp": s.start_time,
                "description": s.description
            } for s in scenes]
        }
    
    def delete_video(self, video_id: int, user_id: int) -> bool:
        """Delete video and its scenes"""
        video = self.get_video_by_id(video_id, user_id)
        if not video:
            return False
        
        # Delete thumbnail files
        thumbnail_dir = os.path.join(settings.UPLOAD_DIR, "thumbnails", str(video_id))
        if os.path.exists(thumbnail_dir):
            import shutil
            shutil.rmtree(thumbnail_dir)
        
        # Delete video file
        if os.path.exists(video.file_path):
            os.remove(video.file_path)
        
        # Delete scenes from database
        self.db.query(Scene).filter(Scene.video_id == video_id).delete()
        
        # Delete video record
        self.db.delete(video)
        self.db.commit()
        
        return True