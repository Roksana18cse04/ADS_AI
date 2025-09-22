import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import moviepy.editor as mp
from rembg import remove
import os

from app.utils.logo_resize import resize_logo_smart, get_optimal_logo_size, preprocess_logo
from app.utils.bg_remove import remove_background_rembg, remove_background_color_range, remove_background_grabcut, remove_background_pil_chroma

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

def analyze_logo_size(logo_path, video_width=1920, video_height=1080):
    """
    Analyze logo size and provide recommendations
    
    Args:
        logo_path: Path to logo
        video_width, video_height: Reference video dimensions
    
    Returns:
        dict: Analysis results and recommendations
    """
    img = Image.open(logo_path)
    logo_width, logo_height = img.size
    
    # Calculate metrics
    width_ratio = logo_width / video_width
    height_ratio = logo_height / video_height
    aspect_ratio = logo_width / logo_height
    
    # Determine status
    status = "optimal"
    recommendations = []
    
    if width_ratio > 0.25:
        status = "too_large"
        recommendations.append(f"Logo width is {width_ratio:.1%} of video width (reduce to 10-15%)")
    elif width_ratio < 0.03:
        status = "too_small" 
        recommendations.append(f"Logo width is {width_ratio:.1%} of video width (increase to 8-12%)")
    
    if height_ratio > 0.4:
        recommendations.append(f"Logo height is {height_ratio:.1%} of video height (max 25% recommended)")
    
    # Calculate recommended dimensions
    target_width = int(video_width * 0.1)  # 10% of video width
    target_height = int(target_width / aspect_ratio)
    
    analysis = {
        'original_size': (logo_width, logo_height),
        'video_size': (video_width, video_height),
        'width_ratio': width_ratio,
        'height_ratio': height_ratio,
        'aspect_ratio': aspect_ratio,
        'status': status,
        'recommendations': recommendations,
        'suggested_size': (target_width, target_height),
        'scale_factor': target_width / logo_width
    }
    
    return analysis

def batch_process_smart(video_folder, logo_path, output_folder, 
                       bg_removal_method='auto', target_scale=0.1, **kwargs):
    """
    Batch process with smart preprocessing
    """
    import glob
    
    os.makedirs(output_folder, exist_ok=True)
    
    # Analyze logo first
    print("Analyzing logo...")
    analysis = analyze_logo_size(logo_path)
    print(f"Logo analysis: {analysis['status']}")
    for rec in analysis['recommendations']:
        print(f"  - {rec}")
    
    # Process videos
    video_extensions = ['*.mp4', '*.avi', '*.mov', '*.mkv', '*.wmv']
    video_files = []
    
    for ext in video_extensions:
        video_files.extend(glob.glob(os.path.join(video_folder, ext)))
    
    for video_path in video_files:
        filename = os.path.basename(video_path)
        name, ext = os.path.splitext(filename)
        output_path = os.path.join(output_folder, f"{name}_with_logo{ext}")
        
        print(f"\nProcessing: {filename}")
        try:
            add_logo_with_preprocessing(
                video_path, logo_path, output_path,
                bg_removal_method=bg_removal_method,
                target_scale=target_scale,
                **kwargs
            )
            print(f"✓ Completed: {filename}")
        except Exception as e:
            print(f"✗ Error processing {filename}: {e}")

# Usage examples
if __name__ == "__main__":
    
    # Example 1: Complete preprocessing (recommended for any logo)
    add_logo_with_preprocessing(
        video_path="input_video.mp4",
        logo_path="huge_logo_with_background.jpg",  # Any size, any background
        output_path="output_perfect_logo.mp4",
        bg_removal_method='auto',  # Remove background with AI
        target_scale=0.12,  # 12% of video width
        position="bottom-right",
        opacity=0.8,
        auto_resize=True  # Automatically resize if too big/small
    )
    
    # Example 2: Analyze logo before processing
    analysis = analyze_logo_size("my_logo.png", 1920, 1080)
    print(f"Logo status: {analysis['status']}")
    print(f"Current size: {analysis['original_size']}")
    print(f"Recommended size: {analysis['suggested_size']}")
    print(f"Scale factor needed: {analysis['scale_factor']:.2f}")
    for rec in analysis['recommendations']:
        print(f"  - {rec}")
    
    # Example 3: Just resize a logo (no background removal)
    resize_logo_smart(
        logo_path="huge_logo.png",
        output_path="resized_logo.png", 
        target_width=200,
        target_height=100,
        method='lanczos',  # High quality resize
        maintain_aspect=True
    )
    
    # Example 4: Preprocess logo only (save for later use)
    processed_logo = preprocess_logo(
        logo_path="original_logo.jpg",
        video_width=1920,
        video_height=1080,
        remove_bg=True,
        bg_method='color_range',
        bg_color='white',
        tolerance=30,
        target_scale=0.1
    )
    print(f"Processed logo saved as: {processed_logo}")
    
    # Example 5: Handle different logo scenarios
    scenarios = [
        # Scenario 1: Huge logo with white background
        {
            'logo': "huge_logo_white_bg.png",
            'output': "video_huge_logo.mp4",
            'bg_method': 'color_range',
            'bg_color': 'white',
            'target_scale': 0.08  # Smaller for huge logos
        },
        # Scenario 2: Small logo with complex background
        {
            'logo': "small_logo_complex_bg.jpg", 
            'output': "video_small_logo.mp4",
            'bg_method': 'auto',
            'target_scale': 0.15  # Larger for small logos
        },
        # Scenario 3: Medium logo, no background removal needed
        {
            'logo': "medium_logo_transparent.png",
            'output': "video_medium_logo.mp4", 
            'bg_method': 'none',
            'target_scale': 0.1
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n=== Scenario {i} ===")
        try:
            add_logo_with_preprocessing(
                video_path="input_video.mp4",
                logo_path=scenario['logo'],
                output_path=scenario['output'],
                bg_removal_method=scenario['bg_method'],
                target_scale=scenario['target_scale'],
                position="bottom-right",
                **{k: v for k, v in scenario.items() if k.startswith('bg_')}
            )
        except Exception as e:
            print(f"Failed scenario {i}: {e}")
    
    # Example 6: Batch processing with smart sizing
    batch_process_smart(
        video_folder="input_videos/",
        logo_path="company_logo_any_size.png", 
        output_folder="output_videos/",
        bg_removal_method='auto',
        target_scale=0.1,  # Will be adjusted automatically if logo is too big/small
        position="top-right",
        opacity=0.75
    )
    
    # Example 7: Manual size optimization
    logo_path = "test_logo.png"
    
    # First analyze
    analysis = analyze_logo_size(logo_path, 1920, 1080)
    
    if analysis['status'] != 'optimal':
        print("Logo needs resizing...")
        
        # Get optimal dimensions
        optimal_width, optimal_height, _ = get_optimal_logo_size(
            1920, 1080,  # Video dimensions
            analysis['original_size'][0], analysis['original_size'][1],  # Logo dimensions
            target_scale=0.1
        )
        
        # Resize
        resize_logo_smart(
            logo_path, 
            "optimized_logo.png",
            optimal_width, 
            optimal_height
        )
        
        # Use optimized logo
        logo_to_use = "optimized_logo.png"
    else:
        logo_to_use = logo_path
    
    # Add to video
    add_logo_moviepy(
        "input_video.mp4",
        logo_to_use,
        "final_output.mp4"
    )