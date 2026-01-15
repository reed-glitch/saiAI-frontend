import os
import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
import uuid
from datetime import datetime

class SceneDetector:
    """Scene detection using OpenCV"""
    
    def __init__(self, threshold: float = 30.0, min_scene_length: float = 0.5):
        self.threshold = threshold
        self.min_scene_length = min_scene_length
        
    def calculate_frame_difference(self, frame1: np.ndarray, frame2: np.ndarray) -> float:
        """Calculate difference between two frames"""
        if frame1 is None or frame2 is None:
            return 0.0
            
        # Convert to grayscale
        gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
        
        # Calculate absolute difference
        diff = cv2.absdiff(gray1, gray2)
        
        # Calculate percentage of different pixels
        non_zero = np.count_nonzero(diff)
        total_pixels = diff.size
        percent_diff = (non_zero / total_pixels) * 100
        
        return percent_diff
    
    def detect_scenes(self, video_path: str, output_dir: str) -> List[Dict]:
        """Detect scenes in video and extract thumbnails"""
        if not os.path.exists(video_path):
            return [{"error": "Video file not found"}]
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return [{"error": "Cannot open video file"}]
        
        os.makedirs(output_dir, exist_ok=True)
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        scenes = []
        prev_frame = None
        scene_start = 0
        scene_count = 0
        
        frame_idx = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            timestamp = frame_idx / fps if fps > 0 else frame_idx
            
            if prev_frame is not None:
                # Calculate difference
                diff = self.calculate_frame_difference(prev_frame, frame)
                
                # Check if scene change detected
                if diff > self.threshold:
                    # Check minimum scene length
                    scene_duration = timestamp - scene_start
                    if scene_duration >= self.min_scene_length:
                        scene_count += 1
                        
                        # Save thumbnail
                        thumbnail_path = os.path.join(output_dir, f"scene_{scene_count:04d}.jpg")
                        cv2.imwrite(thumbnail_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                        
                        scenes.append({
                            "id": scene_count,
                            "start_time": scene_start,
                            "end_time": timestamp,
                            "duration": scene_duration,
                            "thumbnail_path": thumbnail_path,
                            "timestamp": self._format_timestamp(timestamp),
                            "confidence": min(diff / 100, 1.0)
                        })
                    
                    scene_start = timestamp
            
            prev_frame = frame.copy()
            frame_idx += 1
            
            # Progress indicator
            if frame_idx % 100 == 0:
                progress = (frame_idx / frame_count) * 100
                print(f"  Processing: {progress:.1f}% ({frame_idx}/{frame_count} frames)")
        
        cap.release()
        
        # Add final scene if exists
        if scene_start < (frame_count / fps if fps > 0 else frame_count):
            scene_count += 1
            thumbnail_path = os.path.join(output_dir, f"scene_{scene_count:04d}.jpg")
            cv2.imwrite(thumbnail_path, prev_frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            
            scenes.append({
                "id": scene_count,
                "start_time": scene_start,
                "end_time": frame_count / fps if fps > 0 else frame_count,
                "duration": (frame_count / fps if fps > 0 else frame_count) - scene_start,
                "thumbnail_path": thumbnail_path,
                "timestamp": self._format_timestamp(scene_start),
                "confidence": 0.8
            })
        
        return scenes
    
    def _format_timestamp(self, seconds: float) -> str:
        """Format seconds to HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def extract_keyframes(self, video_path: str, num_keyframes: int = 10) -> List[Tuple[float, str]]:
        """Extract evenly spaced keyframes from video"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return []
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        if num_keyframes > total_frames:
            num_keyframes = total_frames
        
        keyframes = []
        interval = total_frames // num_keyframes
        
        for i in range(num_keyframes):
            frame_idx = i * interval
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            
            ret, frame = cap.read()
            if ret:
                timestamp = frame_idx / fps if fps > 0 else frame_idx
                timestamp_str = self._format_timestamp(timestamp)
                keyframes.append((timestamp, timestamp_str))
        
        cap.release()
        return keyframes


class VideoMetadata:
    """Extract video metadata"""
    
    @staticmethod
    def extract(video_path: str) -> Dict:
        if not os.path.exists(video_path):
            return {"error": "Video file not found"}
        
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
            "duration": duration,
            "duration_formatted": VideoMetadata._format_duration(duration),
            "fps": fps,
            "frame_count": frame_count,
            "resolution": f"{width}x{height}",
            "width": width,
            "height": height,
            "aspect_ratio": round(width / max(height, 1), 2),
            "file_size": os.path.getsize(video_path) if os.path.exists(video_path) else 0
        }
    
    @staticmethod
    def _format_duration(seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        if hours > 0:
            return f"{hours}:{minutes:02d}:{secs:02d}"
        return f"{minutes}:{secs:02d}"