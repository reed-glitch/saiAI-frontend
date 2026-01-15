#!/usr/bin/env python3
"""
saiAI Advanced Scene Detection and Search Demo
Test scene detection on sample videos
"""

import os
import cv2
import numpy as np
from app.utils.video_processor import VideoProcessor
import time

def analyze_video_with_scene_detection(video_path: str):
    """Advanced scene detection on video"""
    print(f"🎬 Analyzing video: {video_path}")
    
    if not os.path.exists(video_path):
        print(f"❌ Video file not found: {video_path}")
        return None
    
    processor = VideoProcessor(video_path)
    video_info = processor.get_video_info()
    
    if "error" in video_info:
        print(f"❌ Error reading video: {video_info['error']}")
        return None
    
    print(f"📊 Video Info:")
    print(f"   Duration: {video_info['duration']:.2f}s")
    print(f"   Resolution: {video_info['resolution']}")
    print(f"   FPS: {video_info['fps']:.2f}")
    print(f"   Total frames: {video_info['frame_count']}")
    
    # Extract frames for scene detection
    frames = processor.extract_frames(interval_seconds=1)
    print(f"🖼️ Extracted {len(frames)} frames for analysis")
    
    if len(frames) < 2:
        print("⚠️  Not enough frames for scene detection")
        return video_info
    
    # Perform advanced scene detection
    scenes = detect_scenes_advanced(frames)
    print(f"🎭 Detected {len(scenes)} scenes")
    
    # Generate scene summary
    print("\n📋 Scene Summary:")
    for i, scene in enumerate(scenes, 1):
        start_time = scene['start_time']
        end_time = scene['end_time']
        duration = end_time - start_time
        print(f"   Scene {i}: {start_time:.1f}s - {end_time:.1f}s (duration: {duration:.1f}s)")
    
    return {
        "video_info": video_info,
        "scenes": scenes,
        "total_frames": len(frames)
    }

def detect_scenes_advanced(frames):
    """Advanced scene detection using multiple methods"""
    scenes = []
    prev_frame = frames[0][1]
    scene_start_idx = 0
    scene_start_time = frames[0][0]
    
    for i in range(1, len(frames)):
        current_frame = frames[i][1]
        current_time = frames[i][0]
        
        # Multiple detection methods
        histogram_diff = calculate_histogram_difference(prev_frame, current_frame)
        pixel_diff = calculate_pixel_difference(prev_frame, current_frame)
        edge_diff = calculate_edge_difference(prev_frame, current_frame)
        
        # Combine methods for better detection
        scene_change_score = (histogram_diff * 0.4 + pixel_diff * 0.3 + edge_diff * 0.3)
        
        threshold = 25.0  # Dynamic threshold
        
        if scene_change_score > threshold:
            # Scene change detected
            scene = {
                "start_frame": scene_start_idx,
                "end_frame": i - 1,
                "start_time": scene_start_time,
                "end_time": frames[i-1][0],
                "change_score": scene_change_score,
                "detection_method": "advanced_hybrid"
            }
            scenes.append(scene)
            
            scene_start_idx = i
            scene_start_time = current_time
        
        prev_frame = current_frame
    
    # Add final scene
    if len(frames) > 0:
        final_scene = {
            "start_frame": scene_start_idx,
            "end_frame": len(frames) - 1,
            "start_time": scene_start_time,
            "end_time": frames[-1][0],
            "change_score": 0,
            "detection_method": "advanced_hybrid"
        }
        scenes.append(final_scene)
    
    return scenes

def calculate_histogram_difference(frame1, frame2):
    """Calculate histogram difference between frames"""
    hist1 = cv2.calcHist([frame1], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    hist2 = cv2.calcHist([frame2], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    
    cv2.normalize(hist1, hist1, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    cv2.normalize(hist2, hist2, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    
    correlation = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
    return (1 - correlation)  # Convert to difference score

def calculate_pixel_difference(frame1, frame2):
    """Calculate pixel-level difference between frames"""
    diff = cv2.absdiff(frame1, frame2)
    mean_diff = np.mean(diff)
    return mean_diff / 255.0  # Normalized difference

def calculate_edge_difference(frame1, frame2):
    """Calculate edge-based difference between frames"""
    gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
    
    edges1 = cv2.Canny(gray1, 50, 150)
    edges2 = cv2.Canny(gray2, 50, 150)
    
    diff = cv2.absdiff(edges1, edges2)
    edge_diff = np.mean(diff) / 255.0
    return edge_diff

def create_demo_video(video_path: str, scenes, output_path: str):
    """Create demo video showing detected scenes"""
    print(f"🎥 Creating demo video: {output_path}")
    
    processor = VideoProcessor(video_path)
    fps = processor.cap.get(cv2.CAP_PROP_FPS)
    width = int(processor.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(processor.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # Create output video
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    processor.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    
    # Create demo with scene boundaries
    for i, scene in enumerate(scenes):
        start_frame = scene['start_frame']
        end_frame = scene['end_frame']
        
        # Write frames for this scene
        for frame_idx in range(start_frame, end_frame + 1):
            processor.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = processor.cap.read()
            if ret:
                # Add scene boundary overlay
                if frame_idx == start_frame or frame_idx == end_frame:
                    # Draw green border for scene boundary
                    cv2.rectangle(frame, (50, 50), (width-50, height-50), (0, 255, 0), 2)
                    cv2.putText(frame, f"Scene {i+1}", (60, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                out.write(frame)
    
    out.release()
    processor.cap.release()
    print(f"✅ Demo video created: {output_path}")

def main():
    """Test scene detection on sample videos"""
    print("🚀 saiAI Advanced Scene Detection Demo")
    print("=" * 50)
    
    # Look for sample videos
    sample_videos = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                sample_videos.append(os.path.join(root, file))
    
    if not sample_videos:
        print("❌ No sample videos found. Please add video files to test.")
        return
    
    # Process each sample video
    for video_path in sample_videos:
        print(f"\n{'='*60}")
        result = analyze_video_with_scene_detection(video_path)
        
        if result:
            # Create demo video
            demo_output = video_path.replace('.', '_demo').replace('.', '_demo').replace('.', '_demo')
            if not demo_output.endswith('.mp4'):
                demo_output += '.mp4'
            
            create_demo_video(video_path, result['scenes'], demo_output)
    
    print("\n" + "=" * 50)
    print("🎯 saiAI Scene Detection Demo Complete!")

if __name__ == "__main__":
    main()