
# import cv2
# import numpy as np
# from PIL import Image, ImageEnhance, ImageFilter
# import os

# def merge_images(product_path, logo_path, output_path, 
#                 position='bottom-right', logo_scale=0.2, opacity=0.8, 
#                 margin=20, blend_mode='normal', auto_resize_logo=True,
#                 background_removal='auto'):
#     """
#     Merge two images: product + logo (with smart positioning and blending)
    
#     Args:
#         product_path: Path to main product image
#         logo_path: Path to logo image
#         output_path: Path for merged output image
#         position: Logo position ('top-left', 'top-right', 'bottom-left', 'bottom-right', 
#                  'center', 'top-center', 'bottom-center', or (x, y) coordinates)
#         logo_scale: Logo scale relative to product image width (0.1 = 10%)
#         opacity: Logo opacity (0.0 to 1.0)
#         margin: Margin from edges in pixels
#         blend_mode: Blending mode ('normal', 'multiply', 'overlay', 'soft_light')
#         auto_resize_logo: Whether to automatically resize oversized logos
#         background_removal: Background removal method ('auto', 'white', 'black', 'none', or RGB tuple)
    
#     Returns:
#         str: Path to output image
#     """
    
#     # Load main product image
#     product_img = Image.open(product_path).convert('RGBA')
#     product_width, product_height = product_img.size
    
#     print(f"Product image size: {product_width}x{product_height}")
    
#     # Load and preprocess logo
#     logo_img = Image.open(logo_path).convert('RGBA')
#     logo_width, logo_height = logo_img.size
    
#     print(f"Original logo size: {logo_width}x{logo_height}")
    
#     # Step 1: Remove background if requested
#     if background_removal != 'none':
#         logo_img = remove_image_background(logo_img, background_removal)
#         print("✓ Background removed from logo")
    
#     # Step 2: Resize logo if needed
#     if auto_resize_logo:
#         # Calculate target logo size
#         target_logo_width = int(product_width * logo_scale)
#         target_logo_height = int((logo_height / logo_width) * target_logo_width)
        
#         # Ensure logo doesn't exceed reasonable size
#         max_logo_height = int(product_height * 0.4)  # Max 40% of product height
#         if target_logo_height > max_logo_height:
#             target_logo_height = max_logo_height
#             target_logo_width = int((logo_width / logo_height) * target_logo_height)
        
#         if target_logo_width != logo_width or target_logo_height != logo_height:
#             logo_img = logo_img.resize((target_logo_width, target_logo_height), Image.LANCZOS)
#             print(f"✓ Logo resized to: {target_logo_width}x{target_logo_height}")
    
#     logo_width, logo_height = logo_img.size
    
#     # Step 3: Calculate position
#     if isinstance(position, tuple):
#         # Custom coordinates
#         x, y = position
#     else:
#         # Predefined positions
#         positions = {
#             'top-left': (margin, margin),
#             'top-right': (product_width - logo_width - margin, margin),
#             'bottom-left': (margin, product_height - logo_height - margin),
#             'bottom-right': (product_width - logo_width - margin, product_height - logo_height - margin),
#             'center': ((product_width - logo_width) // 2, (product_height - logo_height) // 2),
#             'top-center': ((product_width - logo_width) // 2, margin),
#             'bottom-center': ((product_width - logo_width) // 2, product_height - logo_height - margin),
#         }
#         x, y = positions.get(position, positions['bottom-right'])
    
#     # Ensure logo stays within image bounds
#     x = max(0, min(x, product_width - logo_width))
#     y = max(0, min(y, product_height - logo_height))
    
#     print(f"✓ Logo positioned at: ({x}, {y})")
    
#     # Step 4: Apply blending and opacity
#     logo_img = apply_blend_mode(logo_img, blend_mode)
    
#     # Apply opacity
#     if opacity < 1.0:
#         # Adjust alpha channel for opacity
#         alpha = logo_img.split()[-1]  # Get alpha channel
#         alpha = ImageEnhance.Brightness(alpha).enhance(opacity)
#         logo_img.putalpha(alpha)
    
#     # Step 5: Merge images
#     # Create a copy of product image to work with
#     result_img = product_img.copy()
    
#     # Paste logo onto product image
#     result_img.paste(logo_img, (x, y), logo_img)
    
#     # Step 6: Save result
#     # Convert back to RGB if saving as JPEG
#     if output_path.lower().endswith('.jpg') or output_path.lower().endswith('.jpeg'):
#         # Create white background for JPEG
#         rgb_img = Image.new('RGB', result_img.size, (255, 255, 255))
#         rgb_img.paste(result_img, mask=result_img.split()[-1])
#         rgb_img.save(output_path, 'JPEG', quality=95)
#     else:
#         result_img.save(output_path, 'PNG')
    
#     print(f"✓ Merged image saved: {output_path}")
#     return output_path


# if __name__ == "__main__":
#     # Example usage
#     merge_images(
#         product_path="logo.jpg",
#         logo_path="logo.png",
#         output_path="merged_output.png",
#         position='bottom-right',
#         logo_scale=0.2,
#         opacity=0.8,
#         margin=20,
#         blend_mode='normal',
#         auto_resize_logo=True,
#         background_removal='auto'
#     )


# import cv2
# import numpy as np
# from PIL import Image, ImageEnhance, ImageFilter
# import os

# def merge_images(product_path, logo_path, output_path, 
#                 position='bottom-right', logo_scale=0.2, opacity=0.8, 
#                 margin=20, blend_mode='normal', auto_resize_logo=True,
#                 background_removal='auto'):
#     """
#     Merge two images: product + logo (with smart positioning and blending)
    
#     Args:
#         product_path: Path to main product image
#         logo_path: Path to logo image
#         output_path: Path for merged output image
#         position: Logo position ('top-left', 'top-right', 'bottom-left', 'bottom-right', 
#                  'center', 'top-center', 'bottom-center', or (x, y) coordinates)
#         logo_scale: Logo scale relative to product image width (0.1 = 10%)
#         opacity: Logo opacity (0.0 to 1.0)
#         margin: Margin from edges in pixels
#         blend_mode: Blending mode ('normal', 'multiply', 'overlay', 'soft_light')
#         auto_resize_logo: Whether to automatically resize oversized logos
#         background_removal: Background removal method ('auto', 'white', 'black', 'none', or RGB tuple)
    
#     Returns:
#         str: Path to output image
#     """
    
#     # Load main product image
#     product_img = Image.open(product_path).convert('RGBA')
#     product_width, product_height = product_img.size
    
#     print(f"Product image size: {product_width}x{product_height}")
    
#     # Load and preprocess logo
#     logo_img = Image.open(logo_path).convert('RGBA')
#     logo_width, logo_height = logo_img.size
    
#     print(f"Original logo size: {logo_width}x{logo_height}")
    
#     # Step 1: Remove background if requested
#     if background_removal != 'none':
#         logo_img = remove_image_background(logo_img, background_removal)
#         print("✓ Background removed from logo")
    
#     # Step 2: Resize logo if needed
#     if auto_resize_logo:
#         # Calculate target logo size
#         target_logo_width = int(product_width * logo_scale)
#         target_logo_height = int((logo_height / logo_width) * target_logo_width)
        
#         # Ensure logo doesn't exceed reasonable size
#         max_logo_height = int(product_height * 0.4)  # Max 40% of product height
#         if target_logo_height > max_logo_height:
#             target_logo_height = max_logo_height
#             target_logo_width = int((logo_width / logo_height) * target_logo_height)
        
#         if target_logo_width != logo_width or target_logo_height != logo_height:
#             logo_img = logo_img.resize((target_logo_width, target_logo_height), Image.LANCZOS)
#             print(f"✓ Logo resized to: {target_logo_width}x{target_logo_height}")
    
#     logo_width, logo_height = logo_img.size
    
#     # Step 3: Calculate position
#     if isinstance(position, tuple):
#         # Custom coordinates
#         x, y = position
#     else:
#         # Predefined positions
#         positions = {
#             'top-left': (margin, margin),
#             'top-right': (product_width - logo_width - margin, margin),
#             'bottom-left': (margin, product_height - logo_height - margin),
#             'bottom-right': (product_width - logo_width - margin, product_height - logo_height - margin),
#             'center': ((product_width - logo_width) // 2, (product_height - logo_height) // 2),
#             'top-center': ((product_width - logo_width) // 2, margin),
#             'bottom-center': ((product_width - logo_width) // 2, product_height - logo_height - margin),
#         }
#         x, y = positions.get(position, positions['bottom-right'])
    
#     # Ensure logo stays within image bounds
#     x = max(0, min(x, product_width - logo_width))
#     y = max(0, min(y, product_height - logo_height))
    
#     print(f"✓ Logo positioned at: ({x}, {y})")
    
#     # Step 4: Apply blending and opacity
#     logo_img = apply_blend_mode(logo_img, blend_mode)
    
#     # Apply opacity
#     if opacity < 1.0:
#         # Adjust alpha channel for opacity
#         alpha = logo_img.split()[-1]  # Get alpha channel
#         alpha = ImageEnhance.Brightness(alpha).enhance(opacity)
#         logo_img.putalpha(alpha)
    
#     # Step 5: Merge images
#     # Create a copy of product image to work with
#     result_img = product_img.copy()
    
#     # Paste logo onto product image
#     result_img.paste(logo_img, (x, y), logo_img)
    
#     # Step 6: Save result
#     # Convert back to RGB if saving as JPEG
#     if output_path.lower().endswith('.jpg') or output_path.lower().endswith('.jpeg'):
#         # Create white background for JPEG
#         rgb_img = Image.new('RGB', result_img.size, (255, 255, 255))
#         rgb_img.paste(result_img, mask=result_img.split()[-1])
#         rgb_img.save(output_path, 'JPEG', quality=95)
#     else:
#         result_img.save(output_path, 'PNG')
    
#     print(f"✓ Merged image saved: {output_path}")
#     return output_path

# def remove_image_background(img, method='auto'):
#     """
#     Remove background from PIL Image
    
#     Args:
#         img: PIL Image object
#         method: 'auto', 'white', 'black', or RGB tuple like (255, 255, 255)
    
#     Returns:
#         PIL Image with transparent background
#     """
#     if method == 'auto':
#         try:
#             # Try to use rembg for best results
#             import io
#             from rembg import remove
            
#             # Convert PIL to bytes
#             img_bytes = io.BytesIO()
#             img.save(img_bytes, format='PNG')
#             img_bytes = img_bytes.getvalue()
            
#             # Remove background
#             result_bytes = remove(img_bytes)
            
#             # Convert back to PIL
#             result_img = Image.open(io.BytesIO(result_bytes))
#             return result_img.convert('RGBA')
            
#         except ImportError:
#             print("rembg not available, using color-based removal")
#             method = 'white'  # Fallback to white background removal
    
#     # Color-based background removal
#     img_array = np.array(img.convert('RGBA'))
    
#     if method == 'white':
#         # Remove white background
#         white_bg = np.all(img_array[:, :, :3] > 240, axis=2)  # Near-white pixels
#         img_array[white_bg] = [0, 0, 0, 0]  # Make transparent
#     elif method == 'black':
#         # Remove black background  
#         black_bg = np.all(img_array[:, :, :3] < 15, axis=2)  # Near-black pixels
#         img_array[black_bg] = [0, 0, 0, 0]  # Make transparent
#     elif isinstance(method, (tuple, list)) and len(method) == 3:
#         # Remove custom color
#         target_color = np.array(method)
#         # Calculate color distance
#         distances = np.sqrt(np.sum((img_array[:, :, :3] - target_color) ** 2, axis=2))
#         bg_mask = distances < 30  # Tolerance of 30
#         img_array[bg_mask] = [0, 0, 0, 0]  # Make transparent
    
#     return Image.fromarray(img_array, 'RGBA')

# def apply_blend_mode(logo_img, blend_mode):
#     """
#     Apply different blend modes to logo
    
#     Args:
#         logo_img: PIL Image object
#         blend_mode: 'normal', 'multiply', 'overlay', 'soft_light'
    
#     Returns:
#         PIL Image with blend mode applied
#     """
#     if blend_mode == 'normal':
#         return logo_img
    
#     # Convert to numpy for blend mode operations
#     logo_array = np.array(logo_img).astype(np.float32) / 255.0
    
#     if blend_mode == 'multiply':
#         # Multiply blend (darkens)
#         logo_array[:, :, :3] = logo_array[:, :, :3] * 0.8
#     elif blend_mode == 'overlay':
#         # Overlay blend (increases contrast)
#         logo_array[:, :, :3] = np.where(
#             logo_array[:, :, :3] < 0.5,
#             2 * logo_array[:, :, :3] * 0.5,
#             1 - 2 * (1 - logo_array[:, :, :3]) * (1 - 0.5)
#         )
#     elif blend_mode == 'soft_light':
#         # Soft light blend (subtle effect)
#         logo_array[:, :, :3] = logo_array[:, :, :3] * 0.9 + 0.1
    
#     # Convert back to PIL
#     logo_array = (logo_array * 255).astype(np.uint8)
#     return Image.fromarray(logo_array, 'RGBA')

# def batch_merge_images(product_folder, logo_path, output_folder, **merge_kwargs):
#     """
#     Batch merge logo with multiple product images
    
#     Args:
#         product_folder: Folder containing product images
#         logo_path: Path to logo file
#         output_folder: Output folder for merged images
#         **merge_kwargs: Arguments for merge_images function
#     """
#     import glob
    
#     os.makedirs(output_folder, exist_ok=True)
    
#     # Supported image formats
#     image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp', '*.tiff']
#     image_files = []
    
#     for ext in image_extensions:
#         image_files.extend(glob.glob(os.path.join(product_folder, ext)))
#         image_files.extend(glob.glob(os.path.join(product_folder, ext.upper())))
    
#     print(f"Found {len(image_files)} product images")
    
#     for product_path in image_files:
#         filename = os.path.basename(product_path)
#         name, ext = os.path.splitext(filename)
#         output_path = os.path.join(output_folder, f"{name}_with_logo{ext}")
        
#         print(f"\nProcessing: {filename}")
#         try:
#             merge_images(product_path, logo_path, output_path, **merge_kwargs)
#             print(f"✓ Completed: {filename}")
#         except Exception as e:
#             print(f"✗ Error processing {filename}: {e}")

# def create_watermark_grid(product_path, logo_path, output_path, grid_size=3, 
#                          opacity=0.1, logo_scale=0.15):
#     """
#     Create a grid watermark pattern across the entire image
    
#     Args:
#         product_path: Path to product image
#         logo_path: Path to logo
#         output_path: Output path
#         grid_size: Number of logos per row/column
#         opacity: Watermark opacity
#         logo_scale: Scale of each logo instance
#     """
#     # Load images
#     product_img = Image.open(product_path).convert('RGBA')
#     logo_img = Image.open(logo_path).convert('RGBA')
    
#     product_width, product_height = product_img.size
    
#     # Calculate grid spacing
#     logo_width = int(product_width * logo_scale / grid_size)
#     logo_height = int((logo_img.height / logo_img.width) * logo_width)
    
#     # Resize logo
#     logo_img = logo_img.resize((logo_width, logo_height), Image.LANCZOS)
    
#     # Apply opacity
#     alpha = logo_img.split()[-1]
#     alpha = ImageEnhance.Brightness(alpha).enhance(opacity)
#     logo_img.putalpha(alpha)
    
#     # Calculate positions
#     x_spacing = product_width // grid_size
#     y_spacing = product_height // grid_size
    
#     result_img = product_img.copy()
    
#     # Place logos in grid
#     for row in range(grid_size):
#         for col in range(grid_size):
#             x = col * x_spacing + (x_spacing - logo_width) // 2
#             y = row * y_spacing + (y_spacing - logo_height) // 2
            
#             result_img.paste(logo_img, (x, y), logo_img)
    
#     # Save result
#     if output_path.lower().endswith(('.jpg', '.jpeg')):
#         rgb_img = Image.new('RGB', result_img.size, (255, 255, 255))
#         rgb_img.paste(result_img, mask=result_img.split()[-1])
#         rgb_img.save(output_path, 'JPEG', quality=95)
#     else:
#         result_img.save(output_path, 'PNG')
    
#     print(f"✓ Grid watermark created: {output_path}")
#     return output_path

# # Usage examples
# if __name__ == "__main__":
#     product_path = "product.jpg"
#     logo_path = "logo.png"


#     # Example 1: Basic merge (recommended for most cases)
#     merge_images(
#         product_path=product_path,
#         logo_path=logo_path, 
#         output_path="product_with_logo.jpg",
#         position="bottom-right",
#         logo_scale=0.15,  # 15% of product width
#         opacity=0.8,
#         background_removal='auto'  # Remove logo background automatically
#     )
    
#     # Example 2: Different positions
#     positions = ['top-left', 'top-right', 'bottom-left', 'bottom-right', 'center']
#     for pos in positions:
#         merge_images(
#             product_path=product_path,
#             logo_path=logo_path,
#             output_path=f"product_logo_{pos}.jpg", 
#             position=pos,
#             logo_scale=0.12
#         )
    
#     # Example 3: Custom position (exact coordinates)
#     merge_images(
#         product_path=product_path,
#         logo_path=logo_path,
#         output_path="product_custom_position.jpg",
#         position=(100, 50),  # 100px from left, 50px from top
#         logo_scale=0.1
#     )
    
#     # Example 4: Different blend modes
#     blend_modes = ['normal', 'multiply', 'overlay', 'soft_light']
#     for mode in blend_modes:
#         merge_images(
#             product_path=product_path,
#             logo_path=logo_path,
#             output_path=f"product_blend_{mode}.jpg",
#             blend_mode=mode,
#             opacity=0.7
#         )
    
#     # Example 5: Remove specific background color
#     merge_images(
#         product_path=product_path,
#         logo_path=logo_path,
#         output_path="product_no_white_bg.jpg",
#         background_removal='white',  # Remove white background
#         position="top-right"
#     )
    
#     # Example 6: Batch processing (add logo to all products in folder)
#     # batch_merge_images(
#     #     product_folder="product_images/",
#     #     logo_path="company_logo.png",
#     #     output_folder="branded_products/",
#     #     position="bottom-right",
#     #     logo_scale=0.12,
#     #     opacity=0.8,
#     #     background_removal='auto'
#     # )
    
#     # Example 7: Create watermark grid
#     create_watermark_grid(
#         product_path=product_path,
#         logo_path=logo_path, 
#         output_path="product_watermarked.jpg",
#         grid_size=4,  # 4x4 grid of logos
#         opacity=0.15,
#         logo_scale=0.2
#     )
    
#     # Example 8: E-commerce product branding
#     merge_images(
#         product_path=product_path,
#         logo_path=logo_path,
#         output_path="branded_shoe.jpg",
#         position="top-left",
#         logo_scale=0.08,  # Small, subtle logo
#         opacity=0.9,
#         margin=15,
#         background_removal='auto'
#     )

from PIL import Image
from app.utils.bg_remove import remove_background_rembg
import os 


def merge_images_side_by_side(img1_path, img2_path, output_path):

    # Open the two images
    img1 = Image.open(img1_path)
    img2 = Image.open(img2_path)

    # Resize second image to match first image height (optional)
    img2 = img2.resize((int(img2.width * img1.height / img2.height), img1.height))

    # Create a new blank image with combined width and max height
    new_width = img1.width + img2.width
    new_height = max(img1.height, img2.height)
    new_img = Image.new("RGB", (new_width, new_height), (255, 255, 255))  # white background

    # Paste the two images into the new image
    new_img.paste(img1, (0, 0))
    new_img.paste(img2, (img1.width, 0))

    # Save the result
    new_img.save(output_path)
    print(f"Merged image saved as {output_path}")


