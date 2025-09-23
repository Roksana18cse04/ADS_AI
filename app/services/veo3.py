import os
import time
import logging
from datetime import datetime
from PIL import Image
import cloudinary.uploader
import json
from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY, VVIDEO_DIR
from app.services.enhance import enhance_video_prompt
# Optional utilities if needed
from app.utils.merge_com import merge_images_side_by_side_opencv
from app.utils.bg_remove import remove_background_rembg

logger = logging.getLogger(__name__)

# Initialize Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)

def get_genai_client():
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set!")
    return genai.Client(api_key=GEMINI_API_KEY)


def enhance_video_prompt(prompt, ads_features):
    
    full_prompt = prompt + "\n\n" + json.dumps(ads_features)
    client =  get_genai_client()



    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=["Rewrite and enhance the following prompt for creating an 8-second video ad script. Make it more detailed, vivid, and engaging, suitable for generating a high-quality video ad. Ensure it includes a clear hook, problem statement, solution, benefits, and a strong call to action."
        "\n\n"
        "Here is the original prompt:\n\n" + full_prompt],
        config=types.GenerateContentConfig(
            temperature=0.8,
            system_instruction="""You are an expert ad script generator. Always create exactly 8-second video ad scripts optimized for digital platforms.
            1. Start with a strong hook in the first 2 seconds to grab attention.
            2. Structure the ad into: [Hook] → [Problem] → [Solution] → [Benefits + CTA].
            3. Include visuals, text overlays, and audio cues.
            4. Keep the language short, punchy, and persuasive.
            5. End with a clear call to action.
            6. Ensure the script is engaging and flows naturally within 8 seconds.
            7. Use simple language and avoid jargon.
            8. Make sure the script aligns with the provided ad features and objectives.
            9. Do not exceed 200 words.
            10. Do not add logo if not provided."""
        )
    )
    full_prompt = response.text 
    print("after enhance prompt------", full_prompt)

    return full_prompt


def generate_video(prompt, ads_features, product_image: str = None, logo_image: str = None):
    print("Calling generate_video function...")

    # Check prompt length
    if len(prompt.split()) > 2000:
        raise ValueError("Prompt exceeds the 2000 word limit.")

    # Enhance prompt
    video_prompt = enhance_video_prompt(prompt, ads_features)

    images = []
    image_descriptions = []

    # Process product image
    if product_image and os.path.exists(product_image):
        images.append(Image.open(product_image))
        image_descriptions.append("This is the main product image, highlight it prominently.")

    # Process logo image
    if logo_image and os.path.exists(logo_image):
        images.append(Image.open(logo_image))
        image_descriptions.append("This is the company logo, appear at the end or as watermark.")

    # Append image instructions to prompt
    video_prompt += "\n\nImage instructions:\n" + "\n".join(image_descriptions)
    video_prompt += "Product image should be highlighted prominently."

    # Read bytes if product image exists
    if product_image and os.path.exists(product_image):
        with open(product_image, "rb") as img_file:
            image_bytes = img_file.read()

    # Generate video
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

    # Poll until video is ready
    while not operation.done:
        logger.info("Waiting for video generation to complete...")
        time.sleep(10)
        operation = client.operations.get(operation)

    # Download the video
    video = operation.response.generated_videos[0]
    client.files.download(file=video.video)

    # Dynamic filename
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(VVIDEO_DIR, f"video_{timestamp_str}.mp4")
    video.video.save(output_path)
    print(f"Generated video saved to {output_path}")

    # Upload to Cloudinary
    response = cloudinary.uploader.upload(output_path, resource_type="video")
    cloudinary_url = response.get("secure_url")
    print("Cloudinary URL:", cloudinary_url)

    return cloudinary_url


if __name__ == "__main__":
    # Example ad features
    ads_features = {
        "title": "Dove Shampoo: Nourishment Your Hair Deserves",
        "objective": "Sales",
        "platform": "Facebook",
        "ad_type": "Video Ad",
        "budget_schedule": {
            "daily_budget": 150,
            "total_budget": 4500,
            "campaign_duration": 30
        },
        "audience": {
            "location": "United States",
            "age_range": "18-65+",
            "gender": "Female",
            "interests": [
                "Beauty & Personal Care",
                "Hair Care",
                "Women's Empowerment",
                "Self-care",
                "Healthy Lifestyle"
            ]
        }
    }

    # Optional logo/product images
    logo_path = ""       # provide path if available
    product_path = "image.png"  # provide path if available

    logo_file = logo_path if os.path.exists(logo_path) else None
    product_file = product_path if os.path.exists(product_path) else None

    # Basic prompt
    prompt = f"Create a Facebook video ad for {ads_features['title']} targeting {ads_features['audience']['gender']} in {ads_features['audience']['location']}"

    # Generate video
    video_url = generate_video(prompt, ads_features, product_image=product_file, logo_image=logo_file)

    print("Generated video URL:", video_url)
