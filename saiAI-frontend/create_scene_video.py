import cv2
import numpy as np
import os

def create_scene_test_video(output_path, num_scenes=5, scene_duration=3, fps=24, width=640, height=360):
    """Create a test video with multiple distinct scenes"""
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    colors = [
        (255, 0, 0),    # Red
        (0, 255, 0),    # Green
        (0, 0, 255),    # Blue
        (255, 255, 0),  # Cyan
        (255, 0, 255),  # Magenta
        (0, 255, 255),  # Yellow
        (128, 0, 128),  # Purple
        (255, 165, 0),  # Orange
    ]
    
    for scene_idx in range(num_scenes):
        color = colors[scene_idx % len(colors)]
        start_frame = scene_idx * scene_duration * fps
        
        for frame_offset in range(scene_duration * fps):
            frame_num = start_frame + frame_offset
            t = frame_offset / (scene_duration * fps)
            
            # Smooth transition at scene boundaries
            if frame_offset < 10:
                blend = frame_offset / 10
                bg_color = tuple(int(c * blend) for c in color)
            elif frame_offset > scene_duration * fps - 10:
                blend = (scene_duration * fps - frame_offset) / 10
                bg_color = tuple(int(c * blend) for c in color)
            else:
                bg_color = color
            
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            frame[:] = bg_color
            
            # Scene number text
            cv2.putText(frame, f'SCENE {scene_idx + 1}', (width//2 - 80, height//2 - 20), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
            cv2.putText(frame, f'Frame {frame_num}', (width//2 - 60, height//2 + 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            # Timestamp
            seconds = frame_num / fps
            timestamp = f'{int(seconds // 60):02d}:{int(seconds % 60):02d}'
            cv2.putText(frame, timestamp, (20, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            
            out.write(frame)
    
    out.release()
    print(f"Created test video: {output_path}")
    print(f"Scenes: {num_scenes}, Duration: {num_scenes * scene_duration}s")

if __name__ == "__main__":
    os.chdir('C:/saiai-backend')
    create_scene_test_video('uploads/scene_test_video.mp4', num_scenes=5, scene_duration=3)
    print("Done!")
