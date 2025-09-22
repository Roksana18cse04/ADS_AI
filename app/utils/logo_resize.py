from PIL import Image
import os

from app.utils.bg_remove import remove_background_rembg
import moviepy.editor as mp

# Logo Resizing Functions

def get_optimal_logo_size(video_width, video_height, logo_width, logo_height, 
                         max_scale=0.15, min_scale=0.05, target_scale=0.1):
    """
    Calculate optimal logo size based on video dimensions
    
    Args:
        video_width, video_height: Video dimensions
        logo_width, logo_height: Original logo dimensions
        max_scale: Maximum logo scale relative to video width
        min_scale: Minimum logo scale relative to video width
        target_scale: Preferred logo scale relative to video width
    
    Returns:
        tuple: (new_width, new_height, scale_used)
    """
    # Calculate current logo scale relative to video
    current_scale = logo_width / video_width
    
    # Determine appropriate scale
    if current_scale > max_scale:
        # Logo is too big, scale down
        scale = max_scale
        print(f"Logo is too large ({current_scale:.2%} of video width), scaling down to {scale:.2%}")
    elif current_scale < min_scale:
        # Logo is too small, scale up
        scale = min_scale
        print(f"Logo is too small ({current_scale:.2%} of video width), scaling up to {scale:.2%}")
    else:
        # Logo size is acceptable, use target scale
        scale = target_scale
        print(f"Logo size is acceptable, using target scale of {scale:.2%}")
    
    # Calculate new dimensions maintaining aspect ratio
    new_width = int(video_width * scale)
    new_height = int((logo_height / logo_width) * new_width)
    
    # Ensure logo doesn't exceed video height
    if new_height > video_height * 0.5:  # Max 50% of video height
        new_height = int(video_height * 0.5)
        new_width = int((logo_width / logo_height) * new_height)
        scale = new_width / video_width
        print(f"Logo height adjusted to fit video, final scale: {scale:.2%}")
    
    return new_width, new_height, scale

def resize_logo_smart(logo_path, output_path, target_width, target_height, 
                     method='lanczos', maintain_aspect=True):
    """
    Resize logo with smart scaling and quality preservation
    
    Args:
        logo_path: Path to input logo
        output_path: Path for resized logo
        target_width, target_height: Target dimensions
        method: Resize method ('lanczos', 'bicubic', 'bilinear', 'nearest')
        maintain_aspect: Whether to maintain aspect ratio
    
    Returns:
        tuple: (actual_width, actual_height)
    """
    # Load image
    img = Image.open(logo_path)
    original_width, original_height = img.size
    
    print(f"Original logo size: {original_width}x{original_height}")
    
    # Choose resize method
    resize_methods = {
        'lanczos': Image.LANCZOS,
        'bicubic': Image.BICUBIC,
        'bilinear': Image.BILINEAR,
        'nearest': Image.NEAREST
    }
    
    resize_filter = resize_methods.get(method, Image.LANCZOS)
    
    if maintain_aspect:
        # Calculate aspect ratio
        aspect_ratio = original_width / original_height
        target_aspect_ratio = target_width / target_height
        
        if aspect_ratio > target_aspect_ratio:
            # Logo is wider, fit to width
            new_width = target_width
            new_height = int(target_width / aspect_ratio)
        else:
            # Logo is taller, fit to height
            new_height = target_height
            new_width = int(target_height * aspect_ratio)
    else:
        new_width, new_height = target_width, target_height
    
    # Resize image
    resized_img = img.resize((new_width, new_height), resize_filter)
    
    # Save with optimal settings for transparency
    if img.mode in ('RGBA', 'LA') or 'transparency' in img.info:
        resized_img.save(output_path, 'PNG', optimize=True)
    else:
        resized_img.save(output_path, 'PNG')
    
    print(f"Resized logo to: {new_width}x{new_height}")
    return new_width, new_height

def preprocess_logo(logo_path, video_width, video_height, remove_bg=True, 
                   bg_method='auto', target_scale=0.1, **bg_kwargs):
    """
    Complete logo preprocessing: background removal + smart resizing
    
    Args:
        logo_path: Path to original logo
        video_width, video_height: Video dimensions for optimal sizing
        remove_bg: Whether to remove background
        bg_method: Background removal method
        target_scale: Target logo scale relative to video width
        **bg_kwargs: Background removal parameters
    
    Returns:
        str: Path to processed logo
    """
    name, ext = os.path.splitext(logo_path)
    processed_path = f"logo/{name}_processed.png"
    
    # Step 1: Remove background if requested
    if remove_bg and bg_method != 'none':
        print("Step 1: Removing background...")
        temp_path = f"logo/{name}_no_bg.png"
        
        try:
            if bg_method == 'auto' or bg_method == 'rembg':
                temp_path = remove_background_rembg(logo_path, temp_path)
            
            logo_path = temp_path  # Use background-removed version
            print("✓ Background removed")
        except Exception as e:
            print(f"Background removal failed: {e}, using original logo")
    
    # Step 2: Get logo dimensions
    img = Image.open(logo_path)
    logo_width, logo_height = img.size
    
    # Step 3: Calculate optimal size
    target_width, target_height, scale_used = get_optimal_logo_size(
        video_width, video_height, logo_width, logo_height, target_scale=target_scale
    )
    
    # Step 4: Resize if needed
    if (logo_width != target_width or logo_height != target_height):
        print("Step 2: Resizing logo...")
        actual_width, actual_height = resize_logo_smart(
            logo_path, processed_path, target_width, target_height
        )
        print(f"✓ Logo resized from {logo_width}x{logo_height} to {actual_width}x{actual_height}")
    else:
        # Just copy the file if no resizing needed
        if logo_path != processed_path:
            import shutil
            shutil.copy2(logo_path, processed_path)
        print("✓ Logo size is optimal, no resizing needed")

    return processed_path



if __name__ == "__main__":
    # Example usage
    video_w, video_h = 1920, 1080
    logo_file = "logo.jpg"
    
    processed_logo = preprocess_logo(
        logo_file, video_w, video_h,
        remove_bg=True,
        bg_method='auto',
        target_scale=0.1
    )
    
    print(f"Processed logo saved at: {processed_logo}")