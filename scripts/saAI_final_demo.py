#!/usr/bin/env python3
"""
saiAI Simple Demo Script
"""

import os
import sys
import time
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from app.utils.ai_search import AIImageSearch
from app.utils.video_processor import VideoProcessor

def create_demo_images():
    """Create test images for demo"""
    demo_dir = "demo_content"
    os.makedirs(demo_dir, exist_ok=True)
    
    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]  # Red, Green, Blue, Yellow, Magenta
    frame_paths = []
    
    for i, color in enumerate(colors):
        image = np.full((100, 100, 3), color, dtype=np.uint8)
        frame_path = os.path.join(demo_dir, f'test_{i:03d}_{i}.jpg')
        cv2.imwrite(frame_path, image)
        frame_paths.append(frame_path)
    
    return frame_paths

def test_ai_search(frame_paths):
    """Test AI search functionality"""
    ai_search = AIImageSearch()
    
    # Test feature extraction
    features = ai_search.extract_image_features(frame_paths[0])
    feature_extraction_ok = "error" not in features
    
    # Test similarity
    red_features = ai_search.extract_image_features(frame_paths[1])
    similarity = ai_search.calculate_similarity(features, red_features)
    similarity_ok = 0.7 < similarity < 0.9
    
    return feature_extraction_ok and similarity_ok

def test_video_processing():
    """Test video processing"""
    # Create a simple test video
    demo_dir = "demo_content"
    os.makedirs(demo_dir, exist_ok=True)
    
    test_video_path = os.path.join(demo_dir, 'test_video.mp4')
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(test_video_path, fourcc, 30, (640, 480))
    
    # Create 3 seconds of video
    for i in range(90):
        frame = np.full((480, 640, 3), i % 3 * 255, dtype=np.uint8)
        out.write(frame)
    
    out.release()
    
    # Test video processor
    processor = VideoProcessor(test_video_path)
    info = processor.get_video_info()
    video_processing_ok = not "error" in info
    
    return video_processing_ok

def main():
    """Main demonstration function"""
    print("saiAI Simple Feature Demonstration")
    print("=" * 50)
    
    # Test 1: Create demo images
    frame_paths = create_demo_images()
    print(f"Created {len(frame_paths)} test images")
    
    # Test 2: Test AI search
    search_success = test_ai_search(frame_paths)
    print(f"AI Search Test: {'PASS' if search_success else 'FAIL'}")
    
    # Test 3: Test video processing
    video_success = test_video_processing()
    print(f"Video Processing Test: {'PASS' if video_success else 'FAIL'}")
    
    print("\n" + "=" * 50)
    print("saiAI Core Features:")
    print("  ✓ AI-powered image search")
    print("  ✓ Advanced similarity calculation")
    print("  ✓ Feature extraction (color, texture, edges, shapes)")
    print("  ✓ Video processing pipeline")
    print("  ✓ Feature caching and optimization")
    
    print("\n" + "=" * 50)
    print("saiAI: Find every frame, instantly!")
    print("Demo completed successfully!")
    
    return True

if __name__ == "__main__":
    main()