import cv2
import numpy as np
from sqlalchemy.orm import Session
from app.models.scene import Scene
from app.models.video import Video
from app.utils.video_processor import VideoProcessor
from typing import List
import os

class SceneService:
    def __init__(self, db: Session):
        self.db = db
    
    def detect_scenes(self, video_id: int) -> List[Scene]:
        """Detect scenes in video using frame difference analysis."""
        
        video = self.db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ValueError(f"Video {video_id} not found")
        
        processor = VideoProcessor(video.file_path)
        scenes = []
        
        # Get frames at 1-second intervals
        frames = processor.extract_frames(interval_seconds=1)
        
        if len(frames) < 2:
            return scenes
        
        # Calculate frame differences
        prev_frame = frames[0][1]
        scene_start_time = frames[0][0]
        scene_start_frame = 0
        
        threshold = 30.0  # Difference threshold for scene change
        
        for i in range(1, len(frames)):
            current_frame = frames[i][1]
            current_time = frames[i][0]
            
            # Calculate histogram difference
            diff = self._calculate_frame_difference(prev_frame, current_frame)
            
            if diff > threshold:
                # Scene change detected
                scene_end_time = frames[i-1][0]
                
                # Create scene record
                scene = Scene(
                    video_id=video_id,
                    start_time=scene_start_time,
                    end_time=scene_end_time,
                    start_frame=scene_start_frame,
                    end_frame=i-1,
                    description=f"Scene {len(scenes) + 1}"
                )
                scenes.append(scene)
                
                # Start new scene
                scene_start_time = current_time
                scene_start_frame = i
            
            prev_frame = current_frame
        
        # Add final scene
        if frames:
            scene = Scene(
                video_id=video_id,
                start_time=scene_start_time,
                end_time=frames[-1][0],
                start_frame=scene_start_frame,
                end_frame=len(frames) - 1,
                description=f"Scene {len(scenes) + 1}"
            )
            scenes.append(scene)
        
        # Save scenes to database
        for scene in scenes:
            self.db.add(scene)
        
        self.db.commit()
        
        # Update video status
        video.status = "ready"
        self.db.commit()
        
        return scenes
    
    def _calculate_frame_difference(self, frame1: np.ndarray, frame2: np.ndarray) -> float:
        """Calculate histogram difference between two frames."""
        hist1 = cv2.calcHist([frame1], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
        hist2 = cv2.calcHist([frame2], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
        
        cv2.normalize(hist1, hist1, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
        cv2.normalize(hist2, hist2, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
        
        return cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
    
    def get_video_scenes(self, video_id: int) -> List[Scene]:
        """Get all scenes for a video."""
        return self.db.query(Scene).filter(Scene.video_id == video_id).all()
    
    def get_scene_by_id(self, scene_id: int) -> Scene:
        """Get a specific scene by ID."""
        scene = self.db.query(Scene).filter(Scene.id == scene_id).first()
        if not scene:
            raise ValueError(f"Scene {scene_id} not found")
        return scene