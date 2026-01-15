import cv2
import numpy as np
import os

def create_test_video(output_path, duration_seconds=3, fps=24, width=640, height=360):
    """Create a simple test video with changing frames"""
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    for frame_num in range(duration_seconds * fps):
        # Create a frame with changing colors
        t = frame_num / (duration_seconds * fps)
        
        # Background color changes over time
        r = max(0, min(255, int(100 + 155 * np.sin(t * 2 * np.pi))))
        g = max(0, min(255, int(100 + 155 * np.cos(t * 2 * np.pi))))
        b = max(0, min(255, int(150 + 105 * np.sin(t * np.pi))))
        
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        frame[:] = [b, g, r]
        
        # Add some text
        cv2.putText(frame, f'Frame {frame_num}', (50, height // 2), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        out.write(frame)
    
    out.release()
    print(f"Created test video: {output_path}")

if __name__ == "__main__":
    os.chdir('C:/saiai-backend')
    create_test_video('uploads/test_video.mp4', duration_seconds=5)
    print("Done!")
