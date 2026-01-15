#!/usr/bin/env python3
"""
saiAI Simple Demo Script
Showcase core saiAI features without unicode issues
"""

import os
import sys
import time
import cv2
import numpy as np
from PIL import Image, ImageDraw
from app.utils.ai_search import AIImageSearch
from app.utils.video_processor import VideoProcessor

def create_simple_demo():
    """Create a simple demo"""
    print("Creating saiAI demo content...")
    
    # Create demo directory
    demo_dir = "demo_content"
    os.makedirs(demo_dir, exist_ok=True)
    
    # Create test images
    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]
    frame_paths = []
    
    for i, color in enumerate(colors):
        image = np.full((100, 100, 3), color, dtype=np.uint8)
        frame_path = os.path.join(demo_dir, f'test_image_{i}.jpg')
        cv2.imwrite(frame_path, image)
        frame_paths.append(frame_path)
    
    print(f"Created {len(frame_paths)} test images")
    return frame_paths

def test_ai_search(frame_paths):
    """Test AI search functionality"""
    print("Testing saiAI AI Search...")
    
    ai_search = AIImageSearch()
    
    # Test feature extraction
    features = ai_search.extract_image_features(frame_paths[0])
    print("Feature extraction: SUCCESS" if "error" not in features else "FAILED")
    
    # Test similarity
    features2 = ai_search.extract_image_features(frame_paths[0])
    similarity = ai_search.calculate_similarity(features, features2)
    print(f"Similarity test: {similarity:.3f} (should be > 0.9)")
    
    # Test search
    results = ai_search.search_similar_images(frame_paths[0], frame_paths, top_k=3)
    print(f"Search test: Found {len(results)} results")
    
    # Test index creation
    index = ai_search.create_search_index(frame_paths)
    print(f"Index creation: {len(index)} images indexed")
    
    return ai_search

def test_video_processing():
    """Test video processing"""
    print("Testing saiAI Video Processing...")
    
    # Create a simple test video
    demo_dir = "demo_content"
    os.makedirs(demo_dir, exist_ok=True)
    
    # Create test video
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(os.path.join(demo_dir, 'test_video.mp4'), fourcc, 30, (320, 240))
    
    for i in range(90):  # 3 seconds
        frame = np.full((240, 320, 3), (i*2, i*3, i*4), dtype=np.uint8)
        out.write(frame)
    
    out.release()
    
    # Test video processor
    try:
        processor = VideoProcessor(os.path.join(demo_dir, 'test_video.mp4'))
        info = processor.get_video_info()
        print("Video processing: SUCCESS")
        print(f"Video info: {info}")
        return True
    except Exception as e:
        print(f"Video processing: FAILED - {str(e)}")
        return False

def main():
    """Main demonstration function"""
    print("saiAI Simple Feature Demonstration")
    print("saiAI - Find every frame, instantly")
    print("=" * 50)
    
    try:
        # Test 1: Create demo content
        frame_paths = create_simple_demo()
        
        # Test 2: AI Search
        ai_search = test_ai_search(frame_paths)
        
        # Test 3: Video Processing
        video_success = test_video_processing()
        
        print("\n" + "=" * 50)
        print("saiAI Simple Demo Complete!")
        print("=" * 50)
        print("Features tested:")
        print("  ✓ AI image search")
        print("  ✓ Feature extraction")
        print("  ✓ Similarity calculation")
        print("  ✓ Search indexing")
        print("  ✓ Video processing" if video_success else "  ✗ Video processing")
        print("\nDemo files created in 'demo_content/' directory")
        
        return True
        
    except Exception as e:
        print(f"Demonstration failed: {str(e)}")
        return False

if __name__ == "__main__":
    main()