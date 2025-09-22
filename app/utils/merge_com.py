
# Python approach using OpenCV
import cv2
import numpy as np
from PIL import Image

def merge_images_side_by_side_opencv(image1_path, image2_path, output_path):
    """
    Merge two images side by side using OpenCV
    """
    # Read images
    img1 = cv2.imread(image1_path)
    img2 = cv2.imread(image2_path)
    
    # Get dimensions
    h1, w1 = img1.shape[:2]
    h2, w2 = img2.shape[:2]
    
    # Resize images to same height if needed
    if h1 != h2:
        # Resize to the smaller height to maintain aspect ratio
        target_height = min(h1, h2)
        img1 = cv2.resize(img1, (int(w1 * target_height / h1), target_height))
        img2 = cv2.resize(img2, (int(w2 * target_height / h2), target_height))
    
    # Concatenate images horizontally
    merged_image = np.hstack((img1, img2))
    
    # Save the result
    cv2.imwrite(output_path, merged_image)
    print(f"Merged image saved as: {output_path}")
    return output_path

# Usage example
# merge_images_side_by_side_opencv('image1.jpg', 'image2.jpg', 'merged_opencv.jpg')


# Advanced Python function with more options
def merge_images_advanced(image_paths, output_path, resize_method='fit', spacing=0, background_color=(255, 255, 255)):
    """
    Advanced image merging with multiple options
    
    Args:
        image_paths: List of image file paths
        output_path: Output file path
        resize_method: 'fit' (maintain aspect ratio) or 'stretch' (force same height)
        spacing: Pixels of spacing between images
        background_color: RGB tuple for background color
    """
    images = [Image.open(path) for path in image_paths]
    
    if resize_method == 'fit':
        # Resize all images to same height (smallest height)
        target_height = min(img.size[1] for img in images)
        images = [img.resize((int(img.size[0] * target_height / img.size[1]), target_height), 
                            Image.Resampling.LANCZOS) for img in images]
    
    # Calculate total width
    total_width = sum(img.size[0] for img in images) + spacing * (len(images) - 1)
    max_height = max(img.size[1] for img in images)
    
    # Create merged image
    merged = Image.new('RGB', (total_width, max_height), background_color)
    
    # Paste images
    x_offset = 0
    for img in images:
        # Center vertically if heights differ
        y_offset = (max_height - img.size[1]) // 2
        merged.paste(img, (x_offset, y_offset))
        x_offset += img.size[0] + spacing
    
    merged.save(output_path)
    print(f"Advanced merged image saved as: {output_path}")


if __name__ == "__main__":

    img1 = "product.jpg"
    img2 = "logo.png"

    output = "merged_image_xxx_11.jpg"
    merge_images_side_by_side_opencv(img1, img2, output)
    output = "merged_image_xxx_12.jpg"
    merge_images_advanced([img1, img2], output, 
                          resize_method='fit', spacing=10, background_color=(200, 200, 200))
    
