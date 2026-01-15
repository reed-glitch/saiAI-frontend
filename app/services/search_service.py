from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.models.video import Video
from app.models.scene import Scene
from typing import List, Dict, Optional

class SearchService:
    def __init__(self, db: Session):
        self.db = db
    
    def search_videos(self, query: str, user_id: int, limit: int = 20) -> List[Dict]:
        """Search videos by title, description, and content."""
        
        # Text search in video metadata
        videos = self.db.query(Video).filter(
            and_(
                Video.user_id == user_id,
                Video.status == "ready",
                or_(
                    Video.title.ilike(f"%{query}%"),
                    Video.description.ilike(f"%{query}%")
                )
            )
        ).limit(limit).all()
        
        results = []
        for video in videos:
            results.append({
                "type": "video",
                "id": video.id,
                "title": video.title,
                "duration": video.duration,
                "resolution": video.resolution,
                "status": video.status,
                "created_at": video.created_at.isoformat(),
                "url": f"/api/v1/videos/{video.id}"
            })
        
        # Search in scenes
        scenes = self.db.query(Scene).join(Video).filter(
            and_(
                Video.user_id == user_id,
                Video.status == "ready",
                or_(
                    Scene.description.ilike(f"%{query}%"),
                    Scene.tags.ilike(f"%{query}%")
                )
            )
        ).limit(limit).all()
        
        for scene in scenes:
            results.append({
                "type": "scene",
                "id": scene.id,
                "video_id": scene.video_id,
                "title": scene.description,
                "start_time": scene.start_time,
                "end_time": scene.end_time,
                "tags": scene.tags,
                "created_at": scene.created_at.isoformat(),
                "url": f"/api/v1/scenes/{scene.id}"
            })
        
        return results
    
    def search_by_time_range(self, user_id: int, start_time: float, end_time: float) -> List[Scene]:
        """Search scenes within specific time range."""
        return self.db.query(Scene).join(Video).filter(
            and_(
                Video.user_id == user_id,
                Scene.start_time >= start_time,
                Scene.end_time <= end_time
            )
        ).all()
    
    def search_similar_scenes(self, scene_id: int, user_id: int, limit: int = 10) -> List[Scene]:
        """Find scenes similar to a given scene."""
        target_scene = self.db.query(Scene).filter(Scene.id == scene_id).first()
        if not target_scene:
            return []
        
        # Simple similarity based on duration and tags
        scenes = self.db.query(Scene).join(Video).filter(
            and_(
                Video.user_id == user_id,
                Scene.id != scene_id,
                Scene.video_id == target_scene.video_id
            )
        ).limit(limit).all()
        
        # TODO: Implement more sophisticated similarity using image features
        return scenes
    
    def get_all_content(self, user_id: int, skip: int = 0, limit: int = 100) -> Dict:
        """Get all videos and scenes for a user."""
        videos = self.db.query(Video).filter(
            Video.user_id == user_id,
            Video.status == "ready"
        ).offset(skip).limit(limit).all()
        
        scenes = self.db.query(Scene).join(Video).filter(
            Video.user_id == user_id,
            Video.status == "ready"
        ).offset(skip).limit(limit).all()
        
        return {
            "videos": [
                {
                    "id": v.id,
                    "title": v.title,
                    "duration": v.duration,
                    "resolution": v.resolution,
                    "status": v.status,
                    "created_at": v.created_at.isoformat()
                } for v in videos
            ],
            "scenes": [
                {
                    "id": s.id,
                    "video_id": s.video_id,
                    "description": s.description,
                    "start_time": s.start_time,
                    "end_time": s.end_time,
                    "tags": s.tags,
                    "created_at": s.created_at.isoformat()
                } for s in scenes
            ]
        }