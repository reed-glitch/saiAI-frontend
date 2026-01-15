import cv2
import os
from typing import List, Tuple
import numpy as np

class VideoProcessor:
    def __init__(self, video_path: str):
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
    
    def get_video_info(self) -> dict:
        """Extract video metadata"""
        if not self.cap.isOpened():
            return {"error": "Cannot open video file"}
        
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = frame_count / fps if fps > 0 else 0
        
        return {
            "fps": fps,
            "frame_count": frame_count,
            "width": width,
            "height": height,
            "duration": duration,
            "resolution": f"{width}x{height}"
        }
    
    def extract_frames(self, interval_seconds: int = 1) -> List[Tuple[float, np.ndarray]]:
        """Extract frames at specified intervals"""
        if not self.cap.isOpened():
            return []
        
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        interval_frames = int(fps * interval_seconds) if fps > 0 else 30
        
        frames = []
        frame_idx = 0
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            if frame_idx % interval_frames == 0:
                timestamp = frame_idx / fps if fps > 0 else frame_idx / 30
                frames.append((timestamp, frame.copy()))
            
            frame_idx += 1
        
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset to beginning
        return frames
    
    def save_frame(self, frame: np.ndarray, output_path: str) -> bool:
        """Save frame to file"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        return cv2.imwrite(output_path, frame)
    
    def __del__(self):
        if hasattr(self, 'cap') and self.cap.isOpened():
            self.cap.release()