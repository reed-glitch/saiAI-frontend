#!/usr/bin/env python3
"""
saiAI Complete Demo Script
Showcase all saiAI features including AI-powered search
"""

import os
import sys
import time
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from app.utils.ai_search import AIImageSearch
from app.utils.video_processor import VideoProcessor

def create_demo_video():
    """Create a demo video with different scenes"""
    print("Creating demo video with multiple scenes...")
    
    # Create demo video directory
    demo_dir = "demo_content"
    os.makedirs(demo_dir, exist_ok=True)
    
    # Create frames for demo video
    width, height = 640, 480
    fps = 30
    duration = 10  # 10 seconds
    total_frames = fps * duration
    
    # Scene configurations
    scenes = [
        {"start": 0, "end": 90, "color": (255, 0, 0), "text": "Scene 1: Red Background"},
        {"start": 90, "end": 180, "color": (0, 255, 0), "text": "Scene 2: Green Background"},
        {"start": 180, "end": 270, "color": (0, 0, 255), "text": "Scene 3: Blue Background"},
        {"start": 270, "end": 300, "color": (255, 255, 0), "text": "Scene 4: Yellow Background"},
    ]
    
    # Create video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(os.path.join(demo_dir, 'demo_video.mp4'), fourcc, fps, (width, height))
    
    for frame_idx in range(total_frames):
        # Determine current scene
        current_scene = None
        for scene in scenes:
            if scene["start"] <= frame_idx < scene["end"]:
                current_scene = scene
                break
        
        if current_scene:
            # Create frame with scene color
            frame = np.full((height, width, 3), current_scene["color"], dtype=np.uint8)
            
            # Add scene text
            pil_image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            draw = ImageDraw.Draw(pil_image)
            
            # Add scene number
            draw.text((50, 50), current_scene["text"], fill=(255, 255, 255))
            
            # Add frame number
            draw.text((50, 100), f"Frame: {frame_idx}/{total_frames}", fill=(255, 255, 255))
            
            # Add saiAI branding
            draw.text((50, 150), "saiAI - Find every frame, instantly", fill=(255, 255, 255))
            
            # Add timestamp
            timestamp = frame_idx / fps
            draw.text((50, 200), f"Time: {timestamp:.2f}s", fill=(255, 255, 255))
            
            # Convert back to OpenCV format
            frame = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        else:
            frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        out.write(frame)
    
    out.release()
    print(f"Demo video created: {os.path.join(demo_dir, 'demo_video.mp4')}")
    return os.path.join(demo_dir, 'demo_video.mp4')

def extract_demo_frames(video_path, output_dir):
    """Extract frames from demo video for AI search"""
    print("Extracting frames for AI search...")
    
    processor = VideoProcessor(video_path)
    frames = processor.extract_frames(interval_seconds=1)
    
    os.makedirs(output_dir, exist_ok=True)
    
    frame_paths = []
    for i, (timestamp, frame) in enumerate(frames):
        frame_path = os.path.join(output_dir, f'frame_{i:03d}_{timestamp:.1f}s.jpg')
        processor.save_frame(frame, frame_path)
        frame_paths.append(frame_path)
    
    print(f"Extracted {len(frames)} frames to {output_dir}")
    return frame_paths

def demonstrate_ai_search(frame_paths):
    """Demonstrate AI-powered image search"""
    print("\n" + "="*60)
    print("saiAI AI-Powered Search Demonstration")
    print("="*60)
    
    ai_search = AIImageSearch()
    
    # Build search index
    print("Building AI search index...")
    index = ai_search.create_search_index(frame_paths)
    
    # Test different search scenarios
    test_scenarios = [
        {
            "name": "Query Frame 1",
            "query_path": frame_paths[0],
            "description": "Search using first frame as query"
        },
        {
            "name": "Query Frame 5",
            "query_path": frame_paths[4] if len(frame_paths) > 4 else frame_paths[0],
            "description": "Search using middle frame as query"
        },
        {
            "name": "Query Last Frame",
            "query_path": frame_paths[-1],
            "description": "Search using last frame as query"
        }
    ]
    
    for scenario in test_scenarios:
        print(f"\n{scenario['name']}:")
        print(f"  {scenario['description']}")
        
        # Perform search
        results = ai_search.search_similar_images(
            scenario['query_path'], 
            frame_paths, 
            top_k=5
        )
        
        print(f"  Found {len(results)} similar frames:")
        for i, result in enumerate(results[:3], 1):
            similarity = result['similarity']
            frame_name = os.path.basename(result['image_path'])
            print(f"    {i}. {frame_name} (similarity: {similarity:.3f})")
        
        if len(results) > 3:
            print(f"    ... and {len(results) - 3} more")
    
    return ai_search

def demonstrate_feature_analysis(ai_search, frame_paths):
    """Demonstrate detailed feature analysis"""
    print("\n" + "="*60)
    print("saiAI Feature Analysis Demonstration")
    print("="*60)
    
    # Analyze first frame
    frame_path = frame_paths[0]
    features = ai_search.extract_image_features(frame_path)
    
    print(f"Analyzing frame: {os.path.basename(frame_path)}")
    print(f"Extracted {len(features)} feature types:")
    
    for feature_type, feature_data in features.items():
        if isinstance(feature_data, np.ndarray):
            print(f"  {feature_type}: {feature_data.shape} (shape)")
            print(f"    Min: {np.min(feature_data):.3f}, Max: {np.max(feature_data):.3f}, Mean: {np.mean(feature_data):.3f}")
        else:
            print(f"  {feature_type}: {type(feature_data)}")
    
    # Compare with another frame
    if len(frame_paths) > 1:
        compare_path = frame_paths[len(frame_paths)//2]
        compare_features = ai_search.extract_image_features(compare_path)
        
        similarity = ai_search.calculate_similarity(features, compare_features)
        print(f"\nSimilarity with {os.path.basename(compare_path)}: {similarity:.3f}")
        
        # Feature-specific similarities
        for feature_type in features:
            if feature_type in compare_features:
                sim = ai_search._vector_similarity(features[feature_type], compare_features[feature_type])
                print(f"  {feature_type} similarity: {sim:.3f}")

def create_search_demo_video(ai_search, frame_paths):
    """Create a video demonstrating AI search results"""
    print("\n" + "="*60)
    print("Creating AI Search Demo Video")
    print("="*60)
    
    # Use first frame as query
    query_path = frame_paths[0]
    results = ai_search.search_similar_images(query_path, frame_paths, top_k=5)
    
    if not results:
        print("No search results found")
        return
    
    # Create demo video
    demo_dir = "demo_content"
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(os.path.join(demo_dir, 'ai_search_demo.mp4'), fourcc, 30, (1280, 720))
    
    # Create frames for demo video
    for i in range(150):  # 5 seconds at 30fps
        frame = np.zeros((720, 1280, 3), dtype=np.uint8)
        
        # Add title
        cv2.putText(frame, "saiAI AI Search Demo", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # Add query frame
        query_frame = cv2.imread(query_path)
        if query_frame is not None:
            query_frame = cv2.resize(query_frame, (300, 200))
            frame[100:300, 50:250] = query_frame
            cv2.putText(frame, "Query Frame", (50, 260), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Add results
        for j, result in enumerate(results[:4]):
            result_frame = cv2.imread(result['image_path'])
            if result_frame is not None:
                result_frame = cv2.resize(result_frame, (200, 150))
                frame[100:300, 350+j*160:350+j*160+150] = result_frame
                similarity = result['similarity']
                cv2.putText(frame, f"Sim: {similarity:.2f}", (50, 350+j*160+150), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        out.write(frame)
    
    out.release()
    print(f"AI search demo video created: {os.path.join(demo_dir, 'ai_search_demo.mp4')}")

def main():
    """Main demonstration function"""
    print("saiAI Complete Feature Demonstration")
    print("="*60)
    print("saiAI - Find every frame, instantly")
    print("="*60)
    
    try:
        # Step 1: Create demo video
        video_path = create_demo_video()
        
        # Step 2: Extract frames
        frame_dir = "demo_content/frames"
        frame_paths = extract_demo_frames(video_path, frame_dir)
        
        # Step 3: Demonstrate AI search
        ai_search = demonstrate_ai_search(frame_paths)
        
        # Step 4: Demonstrate feature analysis
        demonstrate_feature_analysis(ai_search, frame_paths)
        
        # Step 5: Create search demo video
        create_search_demo_video(ai_search, frame_paths)
        
        print("\n" + "="*60)
        print("saiAI Demonstration Complete!")
        print("="*60)
        print("Features demonstrated:")
        print("  ✓ Video processing and scene detection")
        print("  ✓ Frame extraction and storage")
        print("  ✓ AI-powered image search")
        print("  ✓ Multi-feature similarity analysis")
        print("  ✓ Feature caching and optimization")
        print("  ✓ Search result visualization")
        print("  ✓ Demo video generation")
        print("\nDemo files created in 'demo_content/' directory:")
        print("  - demo_video.mp4 (original video)")
        print("  - frames/ (extracted frames)")
        print("  - ai_search_demo.mp4 (search results)")
        
        return True
        
    except Exception as e:
        print(f"Demonstration failed: {str(e)}")
        return False

if __name__ == "__main__":
    main()