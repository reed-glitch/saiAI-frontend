import os
import uuid
import cv2
import numpy as np
from fastapi import APIRouter, HTTPException, UploadFile, File, Query
from typing import List, Dict, Any
import asyncio

router = APIRouter()

def get_video_info(video_path: str) -> Dict[str, Any]:
    """Extract video metadata using OpenCV"""
    if not os.path.exists(video_path):
        return {"error": "Video file not found"}
    
    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return {"error": "Cannot open video file"}
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = frame_count / fps if fps > 0 else 0
        
        cap.release()
        
        return {
            "fps": round(fps, 2),
            "frame_count": frame_count,
            "width": width,
            "height": height,
            "duration": round(duration, 2),
            "duration_formatted": f"{int(duration // 60):02d}:{int(duration % 60):02d}",
            "resolution": f"{width}x{height}"
        }
    except Exception as e:
        return {"error": str(e)}

def extract_frames_simple(video_path: str, output_dir: str, interval_seconds: int = 5, max_frames: int = 20) -> List[Dict[str, Any]]:
    """Extract frames from video at regular intervals"""
    scenes = []
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return [{"error": "Cannot open video file"}]
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        interval_frames = int(fps * interval_seconds) if fps > 0 else 30
        frame_idx = 0
        scene_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_idx % interval_frames == 0 and scene_count < max_frames:
                timestamp = frame_idx / fps if fps > 0 else frame_idx / 30
                timestamp_formatted = f"{int(timestamp // 60):02d}:{int(timestamp % 60):02d}"
                
                thumbnail_path = os.path.join(output_dir, f"scene_{scene_count + 1:04d}.jpg")
                cv2.imwrite(thumbnail_path, frame)
                
                scenes.append({
                    "id": scene_count + 1,
                    "start_time": round(timestamp, 2),
                    "timestamp": timestamp_formatted,
                    "thumbnail_path": thumbnail_path,
                    "description": f"Scene at {timestamp_formatted}"
                })
                scene_count += 1
            
            frame_idx += 1
        
        cap.release()
        
    except Exception as e:
        return [{"error": str(e)}]
    
    return scenes

def detect_scenes_simple(video_path: str, output_dir: str, threshold: float = 30.0) -> List[Dict[str, Any]]:
    """Detect scene changes using frame difference"""
    scenes = []
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return [{"error": "Cannot open video file"}]
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        prev_frame = None
        frame_idx = 0
        scene_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.resize(gray, (320, 180))
            
            if prev_frame is not None:
                diff = cv2.absdiff(prev_frame, gray)
                score = np.mean(diff)
                
                if score > threshold:
                    timestamp = frame_idx / fps if fps > 0 else frame_idx / 30
                    timestamp_formatted = f"{int(timestamp // 60):02d}:{int(timestamp % 60):02d}"
                    
                    thumbnail_path = os.path.join(output_dir, f"scene_{scene_count + 1:04d}.jpg")
                    cv2.imwrite(thumbnail_path, frame)
                    
                    scenes.append({
                        "id": scene_count + 1,
                        "start_time": round(timestamp, 2),
                        "timestamp": timestamp_formatted,
                        "thumbnail_path": thumbnail_path,
                        "confidence": min(score / 100, 1.0),
                        "description": f"Scene change at {timestamp_formatted}"
                    })
                    scene_count += 1
            
            prev_frame = gray
            frame_idx += 1
        
        cap.release()
        
    except Exception as e:
        return [{"error": str(e)}]
    
    return scenes

@router.post("/upload")
async def upload_video(
    file: UploadFile = File(...),
    extract_scenes: bool = Query(True, description="Extract key scenes from video"),
    scene_interval: int = Query(5, ge=1, le=60, description="Seconds between scene thumbnails")
):
    """Upload a video and extract scenes/thumbnails"""
    
    allowed_types = [
        'video/mp4', 'video/mpeg', 'video/quicktime', 'video/x-msvideo',
        'video/webm', 'video/x-matroska', 'video/mkv'
    ]
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported video format: {file.content_type}. Allowed: MP4, AVI, MKV, WebM, MOV"
        )
    
    video_id = str(uuid.uuid4())[:8]
    upload_dir = "uploads"
    video_dir = os.path.join(upload_dir, "videos", video_id)
    scenes_dir = os.path.join(upload_dir, "scenes", video_id)
    
    os.makedirs(video_dir, exist_ok=True)
    os.makedirs(scenes_dir, exist_ok=True)
    
    file_extension = os.path.splitext(file.filename)[1] or '.mp4'
    video_filename = f"video{file_extension}"
    video_path = os.path.join(video_dir, video_filename)
    
    try:
        content = await file.read()
        with open(video_path, "wb") as buffer:
            buffer.write(content)
        
        file_size = len(content)
        print(f"Saved video: {video_path} ({file_size / (1024*1024):.2f} MB)")
        
        metadata = get_video_info(video_path)
        if "error" in metadata:
            os.remove(video_path)
            raise HTTPException(status_code=400, detail=metadata["error"])
        
        scenes = []
        if extract_scenes:
            scenes = detect_scenes_simple(video_path, scenes_dir, threshold=25.0)
            
            if not scenes or "error" in scenes[0]:
                scenes = extract_frames_simple(video_path, scenes_dir, interval_seconds=scene_interval)
        
        scene_count = len(scenes) if scenes and "error" not in scenes[0] else 0
        
        result = {
            "id": video_id,
            "title": file.filename,
            "filename": video_filename,
            "file_size": file_size,
            "file_size_mb": round(file_size / (1024*1024), 2),
            "status": "ready",
            "message": "Video uploaded successfully",
            "metadata": metadata,
            "scenes_count": scene_count,
            "scenes": scenes[:50] if scenes and "error" not in scenes[0] else []
        }
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        if os.path.exists(video_path):
            os.remove(video_path)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/status/{video_id}")
async def get_video_status(video_id: str):
    """Get video processing status"""
    video_dir = os.path.join("uploads", "videos", video_id)
    scenes_dir = os.path.join("uploads", "scenes", video_id)
    
    if not os.path.exists(video_dir):
        raise HTTPException(status_code=404, detail="Video not found")
    
    video_files = [f for f in os.listdir(video_dir) if f.endswith(('.mp4', '.avi', '.mkv', '.webm', '.mov'))]
    
    if not video_files:
        raise HTTPException(status_code=404, detail="Video file not found")
    
    video_path = os.path.join(video_dir, video_files[0])
    metadata = get_video_info(video_path)
    
    scenes = []
    if os.path.exists(scenes_dir):
        scene_files = sorted([f for f in os.listdir(scenes_dir) if f.endswith('.jpg')])
        scenes = scene_files
    
    return {
        "id": video_id,
        "status": "ready",
        "metadata": metadata,
        "scenes_count": len(scenes),
        "scenes_available": len(scenes) > 0
    }

@router.delete("/{video_id}")
async def delete_video(video_id: str):
    """Delete uploaded video and its scenes"""
    import shutil
    
    video_dir = os.path.join("uploads", "videos", video_id)
    scenes_dir = os.path.join("uploads", "scenes", video_id)
    
    deleted = False
    
    if os.path.exists(video_dir):
        shutil.rmtree(video_dir)
        deleted = True
    
    if os.path.exists(scenes_dir):
        shutil.rmtree(scenes_dir)
    
    if not deleted:
        raise HTTPException(status_code=404, detail="Video not found")
    
    return {"message": "Video deleted successfully"}
