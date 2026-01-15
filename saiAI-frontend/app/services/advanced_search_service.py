from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.models.video import Video
from app.models.scene import Scene
from app.utils.ai_search import AIImageSearch
from typing import List, Dict, Optional
import os

class AdvancedSearchService:
    """Advanced search service with AI-powered features"""
    
    def __init__(self, db: Session):
        self.db = db
        self.ai_search = AIImageSearch()
        self.search_index = {}
        
    def build_search_index(self, user_id: int) -> Dict:
        """Build AI search index for user's content"""
        print(f"🔍 Building AI search index for user {user_id}")
        
        # Get all videos and scenes for user
        videos = self.db.query(Video).filter(
            Video.user_id == user_id,
            Video.status == "ready"
        ).all()
        
        image_paths = []
        
        # Collect frame images from scenes
        for video in videos:
            scenes = self.db.query(Scene).filter(Scene.video_id == video.id).all()
            
            for scene in scenes:
                if scene.thumbnail_path and os.path.exists(scene.thumbnail_path):
                    image_paths.append(scene.thumbnail_path)
        
        # Build AI search index
        self.search_index = self.ai_search.create_search_index(image_paths)
        
        return {
            "total_videos": len(videos),
            "total_scenes": sum(len(self.db.query(Scene).filter(Scene.video_id == v.id).all()) for v in videos),
            "indexed_images": len(image_paths),
            "search_index_size": len(self.search_index)
        }
    
    def ai_search_by_image(self, query_image_path: str, user_id: int, top_k: int = 10) -> List[Dict]:
        """AI-powered search using image similarity"""
        if not os.path.exists(query_image_path):
            return []
        
        # Get all indexed images for user
        user_images = []
        videos = self.db.query(Video).filter(
            Video.user_id == user_id,
            Video.status == "ready"
        ).all()
        
        for video in videos:
            scenes = self.db.query(Scene).filter(Scene.video_id == video.id).all()
            for scene in scenes:
                if scene.thumbnail_path and os.path.exists(scene.thumbnail_path):
                    user_images.append(scene.thumbnail_path)
        
        # Perform AI search
        ai_results = self.ai_search.search_similar_images(query_image_path, user_images, top_k)
        
        # Convert to search results format
        results = []
        for result in ai_results:
            image_path = result["image_path"]
            similarity = result["similarity"]
            
            # Find corresponding scene
            scene = self.db.query(Scene).filter(Scene.thumbnail_path == image_path).first()
            if scene:
                video = self.db.query(Video).filter(Video.id == scene.video_id).first()
                
                results.append({
                    "type": "scene",
                    "id": scene.id,
                    "video_id": scene.video_id,
                    "video_title": video.title,
                    "scene_description": scene.description,
                    "start_time": scene.start_time,
                    "end_time": scene.end_time,
                    "similarity_score": similarity,
                    "ai_confidence": similarity,
                    "thumbnail_path": scene.thumbnail_path,
                    "search_method": "ai_image_similarity",
                    "url": f"/api/v1/scenes/{scene.id}"
                })
        
        return results
    
    def hybrid_search(self, query: str, user_id: int, image_path: Optional[str] = None, top_k: int = 20) -> List[Dict]:
        """Hybrid search combining text and AI image search"""
        results = []
        
        # Text search results
        text_results = self.text_search(query, user_id, top_k)
        results.extend(text_results)
        
        # AI image search if image provided
        if image_path and os.path.exists(image_path):
            ai_results = self.ai_search_by_image(image_path, user_id, top_k)
            
            # Combine results, avoiding duplicates
            existing_ids = {r["id"] for r in results}
            for ai_result in ai_results:
                if ai_result["id"] not in existing_ids:
                    results.append(ai_result)
        
        # Sort by relevance (AI results get higher priority)
        results.sort(key=lambda x: (
            x.get("ai_confidence", 0) * 0.7 +  # AI confidence
            (1 if x.get("search_method") == "ai_image_similarity" else 0) * 0.3
        ), reverse=True)
        
        return results[:top_k]
    
    def text_search(self, query: str, user_id: int, limit: int = 20) -> List[Dict]:
        """Enhanced text search with better ranking"""
        # Video search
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
            # Calculate text relevance score
            title_score = self._calculate_text_relevance(query, video.title)
            desc_score = self._calculate_text_relevance(query, video.description or "")
            relevance_score = max(title_score, desc_score)
            
            results.append({
                "type": "video",
                "id": video.id,
                "title": video.title,
                "description": video.description,
                "duration": video.duration,
                "resolution": video.resolution,
                "status": video.status,
                "relevance_score": relevance_score,
                "search_method": "text_search",
                "url": f"/api/v1/videos/{video.id}"
            })
        
        # Scene search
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
            video = scene.video
            # Calculate text relevance score
            desc_score = self._calculate_text_relevance(query, scene.description)
            tags_score = self._calculate_text_relevance(query, scene.tags or "")
            relevance_score = max(desc_score, tags_score)
            
            results.append({
                "type": "scene",
                "id": scene.id,
                "video_id": scene.video_id,
                "video_title": video.title,
                "scene_description": scene.description,
                "start_time": scene.start_time,
                "end_time": scene.end_time,
                "tags": scene.tags,
                "relevance_score": relevance_score,
                "search_method": "text_search",
                "url": f"/api/v1/scenes/{scene.id}"
            })
        
        # Sort by relevance score
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        return results
    
    def _calculate_text_relevance(self, query: str, text: str) -> float:
        """Calculate text relevance score"""
        if not text:
            return 0.0
        
        query_lower = query.lower()
        text_lower = text.lower()
        
        # Exact match bonus
        if query_lower == text_lower:
            return 1.0
        
        # Contains query
        if query_lower in text_lower:
            return 0.8
        
        # Word overlap
        query_words = set(query_lower.split())
        text_words = set(text_lower.split())
        
        if not query_words:
            return 0.0
        
        overlap = len(query_words.intersection(text_words))
        overlap_ratio = overlap / len(query_words)
        
        return overlap_ratio * 0.6
    
    def search_by_visual_features(self, user_id: int, features: Dict, top_k: int = 10) -> List[Dict]:
        """Search by specific visual features"""
        results = []
        
        # Get all scenes for user
        scenes = self.db.query(Scene).join(Video).filter(
            Video.user_id == user_id,
            Video.status == "ready"
        ).all()
        
        for scene in scenes:
            if scene.thumbnail_path and os.path.exists(scene.thumbnail_path):
                # Extract features for this scene
                scene_features = self.ai_search.extract_image_features(scene.thumbnail_path)
                
                if "error" not in scene_features:
                    # Calculate feature similarity
                    similarity = self.ai_search.calculate_similarity(features, scene_features)
                    
                    if similarity >= 0.5:  # Threshold for visual similarity
                        video = scene.video
                        
                        results.append({
                            "type": "scene",
                            "id": scene.id,
                            "video_id": scene.video_id,
                            "video_title": video.title,
                            "scene_description": scene.description,
                            "start_time": scene.start_time,
                            "end_time": scene.end_time,
                            "similarity_score": similarity,
                            "search_method": "visual_features",
                            "url": f"/api/v1/scenes/{scene.id}"
                        })
        
        # Sort by similarity
        results.sort(key=lambda x: x["similarity_score"], reverse=True)
        
        return results[:top_k]
    
    def get_search_statistics(self, user_id: int) -> Dict:
        """Get search statistics and analytics"""
        videos = self.db.query(Video).filter(Video.user_id == user_id).all()
        scenes = self.db.query(Scene).join(Video).filter(Video.user_id == user_id).all()
        
        # Calculate statistics
        total_videos = len(videos)
        total_scenes = len(scenes)
        ready_videos = len([v for v in videos if v.status == "ready"])
        processing_videos = len([v for v in videos if v.status == "processing"])
        
        # Scene statistics
        scene_durations = [s.end_time - s.start_time for s in scenes]
        avg_scene_duration = sum(scene_durations) / len(scene_durations) if scene_durations else 0
        
        # Search index statistics
        indexed_images = len(self.search_index)
        
        return {
            "total_videos": total_videos,
            "total_scenes": total_scenes,
            "ready_videos": ready_videos,
            "processing_videos": processing_videos,
            "avg_scene_duration": avg_scene_duration,
            "indexed_images": indexed_images,
            "search_index_size": len(self.search_index),
            "search_methods": ["text_search", "ai_image_similarity", "visual_features", "hybrid_search"],
            "ai_features": ["color_histogram", "texture", "edges", "shape", "global"]
        }