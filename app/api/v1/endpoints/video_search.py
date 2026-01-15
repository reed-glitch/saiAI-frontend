import os
import json
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional

router = APIRouter()

SCENES_DIR = "uploads/scenes"
VIDEOS_DIR = "uploads/videos"

def get_all_scenes() -> List[Dict[str, Any]]:
    scenes = []
    if not os.path.exists(SCENES_DIR):
        return scenes
    for video_id in os.listdir(SCENES_DIR):
        video_scenes_dir = os.path.join(SCENES_DIR, video_id)
        video_info_dir = os.path.join(VIDEOS_DIR, video_id)
        video_title = f"Video {video_id}"
        if os.path.exists(video_info_dir):
            video_files = [f for f in os.listdir(video_info_dir) if f.endswith(('.mp4', '.avi', '.mkv', '.webm', '.mov'))]
            if video_files:
                video_title = os.path.splitext(video_files[0])[0]
        scene_files = sorted([f for f in os.listdir(video_scenes_dir) if f.endswith('.jpg')])
        for i, scene_file in enumerate(scene_files):
            scene_num = i + 1
            timestamp_seconds = (scene_num - 1) * 5
            timestamp = f"{int(timestamp_seconds // 60):02d}:{int(timestamp_seconds % 60):02d}"
            scenes.append({
                "id": f"{video_id}_{scene_num}",
                "video_id": video_id,
                "video_title": video_title,
                "scene_number": scene_num,
                "timestamp": timestamp,
                "timestamp_seconds": timestamp_seconds,
                "thumbnail_path": f"uploads/scenes/{video_id}/{scene_file}",
                "type": "scene"
            })
    return scenes

def search_scenes(query: str, scenes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    query_lower = query.lower()
    results = []
    for scene in scenes:
        match_score = 0
        if query_lower in scene["video_title"].lower():
            match_score += 10
        if query_lower in str(scene["scene_number"]):
            match_score += 5
        if query_lower in scene["timestamp"]:
            match_score += 3
        if match_score > 0:
            results.append({
                **scene,
                "match_score": match_score,
                "similarity": min(0.5 + match_score * 0.1, 0.99)
            })
    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results

@router.get("/search")
async def search_videos(
    q: str = Query(..., description="Search query"),
    limit: int = Query(20, ge=1, le=100)
):
    scenes = get_all_scenes()
    if not scenes:
        return {"query": q, "total_results": 0, "message": "No videos uploaded", "results": []}
    if not q or q.strip() == "":
        return {"query": q, "total_results": len(scenes), "message": f"Showing all {len(scenes)} scenes", "results": scenes}
    results = search_scenes(q, scenes)[:limit]
    return {"query": q, "total_results": len(results), "total_scenes": len(scenes), "message": f"Found {len(results)} scenes", "results": results}

@router.get("/all")
async def get_all_content():
    scenes = get_all_scenes()
    videos_dict = {}
    for scene in scenes:
        video_id = scene["video_id"]
        if video_id not in videos_dict:
            videos_dict[video_id] = {"id": video_id, "title": scene["video_title"], "scenes_count": 0, "scenes": []}
        videos_dict[video_id]["scenes_count"] += 1
        videos_dict[video_id]["scenes"].append({"id": scene["id"], "scene_number": scene["scene_number"], "timestamp": scene["timestamp"], "thumbnail_path": scene["thumbnail_path"]})
    return {"total_videos": len(videos_dict), "total_scenes": len(scenes), "videos": list(videos_dict.values()), "scenes": scenes}

@router.get("/scenes/{video_id}")
async def get_video_scenes(video_id: str):
    video_scenes_dir = os.path.join(SCENES_DIR, video_id)
    video_info_dir = os.path.join(VIDEOS_DIR, video_id)
    if not os.path.exists(video_scenes_dir):
        raise HTTPException(status_code=404, detail="Video not found")
    video_title = f"Video {video_id}"
    if os.path.exists(video_info_dir):
        video_files = [f for f in os.listdir(video_info_dir) if f.endswith(('.mp4', '.avi', '.mkv', '.webm', '.mov'))]
        if video_files:
            video_title = os.path.splitext(video_files[0])[0]
    scene_files = sorted([f for f in os.listdir(video_scenes_dir) if f.endswith('.jpg')])
    scenes = []
    for i, scene_file in enumerate(scene_files):
        scene_num = i + 1
        timestamp_seconds = (scene_num - 1) * 5
        timestamp = f"{int(timestamp_seconds // 60):02d}:{int(timestamp_seconds % 60):02d}"
        scenes.append({"id": f"{video_id}_{scene_num}", "scene_number": scene_num, "timestamp": timestamp, "timestamp_seconds": timestamp_seconds, "thumbnail_path": f"uploads/scenes/{video_id}/{scene_file}"})
    return {"video_id": video_id, "title": video_title, "total_scenes": len(scenes), "scenes": scenes}

@router.get("/status")
async def get_search_status():
    scenes = get_all_scenes()
    videos = set(s["video_id"] for s in scenes)
    return {"status": "operational", "total_videos": len(videos), "total_scenes": len(scenes)}
