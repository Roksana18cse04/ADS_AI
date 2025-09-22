import time
from google import genai
from app.config import GEMINI_API_KEY, VVIDEO_DIR
from app.services.enhance import enhance_image_prompt, enhance_video_prompt
import os
from datetime import datetime
import cloudinary.uploader
import logging
logger = logging.getLogger(__name__)

from PIL import Image
from google.genai import types

client = genai.Client(api_key=GEMINI_API_KEY)

from app.utils.merge_com import merge_images_side_by_side_opencv
from app.utils.bg_remove import remove_background_rembg



# Step 1: Generate an image with Imagen.
def generate_video(prompt, ads_features, product_image, logo_image):
    print("calling to generate video function-------------")

    word_count = len(prompt.split())
    if word_count > 2000:
        raise ValueError("Prompt exceeds the 2000 word limit.")
    
    # enhance prompt 
    video_prompt = enhance_video_prompt(prompt, ads_features)

    # images process
    images = []
    image_descriptions = []

    if product_image and os.path.exists(product_image):
        images.append(Image.open(product_image))
        image_descriptions.append("This is the main product image, highlight it prominently.")

    if logo_image and os.path.exists(logo_image):
        images.append(Image.open(logo_image))
        image_descriptions.append("This is the company logo, appear at the end or as watermark.")

    # adding product and logo image
    video_prompt += "\n\nImage instructions:\n" + "\n".join(image_descriptions)
    video_prompt += "Product image should be highlighted prominently. "


    # product_image = remove_background_rembg(product_image, "product_no_bg.png")
    # product_image = merge_images_side_by_side_opencv(product_image, logo_image, "merged_image_xxx.jpg")
    # print("merged image path---------", product_image)

    
    # product_image = remove_background_rembg(product_image, "product_no_bg_IIIII.png")


    if product_image and os.path.exists(product_image):
        with open(product_image, "rb") as img_file:
            image_bytes = img_file.read()

    if images:
        operation = client.models.generate_videos(
            model="veo-3.0-generate-001",
            prompt=prompt,
            image=types.Image(
                image_bytes=image_bytes,
                mime_type="image/png"
            )
        )
    else:
        operation = client.models.generate_videos(
            model="veo-3.0-generate-001",
            prompt=video_prompt
        )

    # Poll the operation status until the video is ready.
    while not operation.done:
        logger.info("Waiting for video generation to complete...")
        time.sleep(10)
        operation = client.operations.get(operation)

    # Download the video.
    video = operation.response.generated_videos[0]
    client.files.download(file=video.video)

    # dynamic filename set
    now = datetime.now()
    timestamp_str = now.strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(VVIDEO_DIR, f"video_{timestamp_str}.mp4")
    video.video.save(output_path)
    print(f"Generated video saved to {output_path}")

    #upload to cloudinary and get the url
    response = cloudinary.uploader.upload(output_path, resource_type="video")
    cloudinary_url = response.get("secure_url")
    print("cloudinary_url-----------", cloudinary_url)

    return cloudinary_url