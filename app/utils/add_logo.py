import cv2
import numpy as np
import moviepy.editor as mp
import os

from app.utils.logo_resize import preprocess_logo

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

# Enhanced Methods with Background Removal and Smart Resizing

def add_logo_with_preprocessing(video_path, logo_path, output_path, 
                               bg_removal_method='auto', position='bottom-right', 
                               target_scale=0.1, opacity=0.8, margin=20, 
                               auto_resize=True, **bg_kwargs):
    """
    Complete solution: Remove background + Smart resize + Add to video
    
    Args:
        video_path: Path to input video
        logo_path: Path to logo image (any size, any background)
        output_path: Path for output video
        bg_removal_method: Background removal method
        position: Logo position
        target_scale: Target logo scale (0.05-0.2 recommended)
        opacity: Logo opacity
        margin: Margin from edges
        auto_resize: Whether to automatically resize oversized logos
        **bg_kwargs: Background removal parameters
    """
    
    # Get video dimensions first
    video = mp.VideoFileClip(video_path)
    video_width, video_height = video.w, video.h
    video.close()
    
    print(f"Video dimensions: {video_width}x{video_height}")
    
    # Preprocess logo (background removal + resizing)
    if auto_resize or bg_removal_method != 'none':
        processed_logo = preprocess_logo(
            logo_path, video_width, video_height,
            remove_bg=(bg_removal_method != 'none'),
            bg_method=bg_removal_method,
            target_scale=target_scale,
            **bg_kwargs
        )
    else:
        processed_logo = logo_path
    
    try:
        # Add processed logo to video
        print("Step 3: Adding logo to video...")
        add_logo_moviepy(video_path, processed_logo, output_path, 
                        position, 1.0, opacity, margin)  # Use scale=1.0 since we already resized
        print("✓ Video processing completed successfully!")
        
    finally:
        # Clean up processed logo if it's temporary
        if processed_logo != logo_path and os.path.exists(processed_logo):
            os.remove(processed_logo)
            print("✓ Temporary files cleaned up")


if __name__ == "__main__":
    input_video = "input_video.mp4"
    input_logo = "logo.png"
    output_video = "output_video__II.mp4"

    # add_logo_with_preprocessing(
    #     input_video, input_logo, output_video,
    #     bg_removal_method='auto',  
    #     position='bottom-right',
    #     target_scale=0.1,
    #     opacity=0.8,
    #     margin=20,
    #     auto_resize=True,
    # )

    add_animated_logo_moviepy(
        video_path=input_video,
        logo_path=input_logo,
        output_path="output_video_animated__II.mp4",
        animation='fade_in'
    )
