from rembg import remove
import os


def remove_background_rembg(logo_path, output_path=None):
    """
    Remove background using rembg (AI-powered, most accurate)
    Install: pip install rembg
    
    Args:
        logo_path: Path to input logo
        output_path: Path for output (optional, will auto-generate if None)
    """
    if output_path is None:
        name, ext = os.path.splitext(logo_path)
        output_path = f"{name}_no_bg.png"
    
    # Load image
    with open(logo_path, 'rb') as input_file:
        input_data = input_file.read()
    
    # Remove background
    output_data = remove(input_data)
    
    # Save result
    with open(output_path, 'wb') as output_file:
        output_file.write(output_data)
    
    return output_path
