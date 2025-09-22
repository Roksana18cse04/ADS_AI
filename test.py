import cv2
import numpy as np
from PIL import Image, ImageDraw
import moviepy.editor as mp

# Method 1: Using OpenCV (Basic overlay)
def add_logo_opencv(video_path, logo_path, output_path, position='bottom-right', scale=0.1, opacity=0.8):
    """
    Add logo to video using OpenCV
    
    Args:
        video_path: Path to input video
        logo_path: Path to logo image
        output_path: Path for output video
        position: Logo position ('top-left', 'top-right', 'bottom-left', 'bottom-right', 'center')
        scale: Logo scale relative to video (0.1 = 10% of video width)
        opacity: Logo opacity (0.0 to 1.0)
    """
    # Load video
    cap = cv2.VideoCapture(video_path)
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # Load and resize logo
    logo = cv2.imread(logo_path, cv2.IMREAD_UNCHANGED)
    if logo is None:
        raise ValueError("Could not load logo image")
    
    # Resize logo
    logo_width = int(width * scale)
    logo_height = int(logo.shape[0] * (logo_width / logo.shape[1]))
    logo = cv2.resize(logo, (logo_width, logo_height))
    
    # Calculate position
    positions = {
        'top-left': (20, 20),
        'top-right': (width - logo_width - 20, 20),
        'bottom-left': (20, height - logo_height - 20),
        'bottom-right': (width - logo_width - 20, height - logo_height - 20),
        'center': ((width - logo_width) // 2, (height - logo_height) // 2)
    }
    x, y = positions.get(position, positions['bottom-right'])
    
    # Setup video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        # Add logo with transparency
        if logo.shape[2] == 4:  # Logo has alpha channel
            # Extract alpha channel
            alpha = logo[:, :, 3] / 255.0 * opacity
            alpha = np.stack([alpha] * 3, axis=2)
            
            # Blend logo with frame
            roi = frame[y:y+logo_height, x:x+logo_width]
            logo_rgb = logo[:, :, :3]
            blended = roi * (1 - alpha) + logo_rgb * alpha
            frame[y:y+logo_height, x:x+logo_width] = blended.astype(np.uint8)
        else:
            # Simple overlay without transparency
            frame[y:y+logo_height, x:x+logo_width] = cv2.addWeighted(
                frame[y:y+logo_height, x:x+logo_width], 1-opacity, logo, opacity, 0
            )
        
        out.write(frame)
    
    cap.release()
    out.release()
    cv2.destroyAllWindows()

# Method 2: Using MoviePy (Recommended - handles audio and various formats)
def add_logo_moviepy(video_path, logo_path, output_path, position='bottom-right', 
                     scale=0.1, opacity=0.8, margin=20):
    """
    Add logo to video using MoviePy (handles audio and multiple formats)
    
    Args:
        video_path: Path to input video
        logo_path: Path to logo image
        output_path: Path for output video
        position: Logo position
        scale: Logo scale relative to video width
        opacity: Logo opacity (0.0 to 1.0)
        margin: Margin from edges in pixels
    """
    # Load video
    video = mp.VideoFileClip(video_path)
    
    # Load and process logo
    logo = mp.ImageClip(logo_path, transparent=True, duration=video.duration)
    
    # Resize logo
    logo_width = video.w * scale
    logo = logo.resize(width=logo_width)
    
    # Set opacity
    logo = logo.set_opacity(opacity)
    
    # Calculate position with margins
    if position == 'top-left':
        logo = logo.set_position((margin, margin))
    elif position == 'top-right':
        logo = logo.set_position((video.w - logo.w - margin, margin))
    elif position == 'bottom-left':
        logo = logo.set_position((margin, video.h - logo.h - margin))
    elif position == 'bottom-right':
        logo = logo.set_position((video.w - logo.w - margin, video.h - logo.h - margin))
    elif position == 'center':
        logo = logo.set_position(('center', 'center'))
    else:
        # Custom position (x, y) tuple
        logo = logo.set_position(position)
    
    # Composite video and logo
    final_video = mp.CompositeVideoClip([video, logo])
    
    # Write output
    final_video.write_videofile(output_path, codec='libx264', audio_codec='aac')
    
    # Clean up
    video.close()
    logo.close()
    final_video.close()

# Method 3: Advanced MoviePy with custom animations
def add_animated_logo_moviepy(video_path, logo_path, output_path, animation='fade_in'):
    """
    Add animated logo to video
    
    Args:
        animation: 'fade_in', 'slide_in', 'scale_in', 'bounce'
    """
    video = mp.VideoFileClip(video_path)
    logo = mp.ImageClip(logo_path, transparent=True, duration=video.duration)
    
    # Resize logo
    logo = logo.resize(width=video.w * 0.15)
    
    # Apply animation
    if animation == 'fade_in':
        # Fade in during first 2 seconds
        logo = logo.crossfadein(2.0).set_opacity(0.8)
    elif animation == 'slide_in':
        # Slide in from right
        logo = logo.set_position(lambda t: (max(video.w - (video.w * 0.15 + 20) * min(t/2, 1), 
                                                video.w * 0.85), 20))
    elif animation == 'scale_in':
        # Scale in during first 1 second
        logo = logo.resize(lambda t: min(t, 1))
    
    # Position logo (bottom-right with margin)
    if animation != 'slide_in':
        logo = logo.set_position((video.w - logo.w - 20, video.h - logo.h - 20))
    
    # Composite and export
    final_video = mp.CompositeVideoClip([video, logo])
    final_video.write_videofile(output_path, codec='libx264', audio_codec='aac')
    
    # Cleanup
    video.close()
    logo.close()
    final_video.close()

# Method 4: Batch processing multiple videos
def batch_add_logo(video_folder, logo_path, output_folder, **kwargs):
    """
    Add logo to multiple videos in a folder
    """
    import os
    import glob
    
    os.makedirs(output_folder, exist_ok=True)
    
    video_extensions = ['*.mp4', '*.avi', '*.mov', '*.mkv', '*.wmv']
    video_files = []
    
    for ext in video_extensions:
        video_files.extend(glob.glob(os.path.join(video_folder, ext)))
    
    for video_path in video_files:
        filename = os.path.basename(video_path)
        name, ext = os.path.splitext(filename)
        output_path = os.path.join(output_folder, f"{name}_with_logo{ext}")
        
        print(f"Processing: {filename}")
        try:
            add_logo_moviepy(video_path, logo_path, output_path, **kwargs)
            print(f"✓ Completed: {filename}")
        except Exception as e:
            print(f"✗ Error processing {filename}: {e}")

# Usage examples
if __name__ == "__main__":
    # Example 1: Basic logo overlay

    logo_path = "logo.png"
    add_logo_moviepy(
        video_path="input_video.mp4",
        logo_path=logo_path,
        output_path="output_with_logo.mp4",
        position="bottom-right",
        scale=0.12,
        opacity=0.8
    )
    
    # Example 2: Custom position (x, y coordinates)
    add_logo_moviepy(
        video_path="input_video.mp4",
        logo_path=logo_path,
        output_path="output_custom_position.mp4",
        position=(50, 50),  # 50 pixels from left, 50 from top
        scale=0.1
    )
    
    # Example 3: Animated logo
    add_animated_logo_moviepy(
        video_path="input_video.mp4",
        logo_path=logo_path,
        output_path="output_animated_logo.mp4",
        animation="fade_in"
    )
    
    # Example 4: Batch processing
    # batch_add_logo(
    #     video_folder="input_videos/",
    #     logo_path="company_logo.png",
    #     output_folder="output_videos/",
    #     position="top-right",
    #     scale=0.08,
    #     opacity=0.7
    # )