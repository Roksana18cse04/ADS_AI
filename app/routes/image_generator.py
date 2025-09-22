from fastapi import APIRouter
from app.Schema import ImageRequest
from google import genai
from google.genai import types
from app.config import GEMINI_API_KEY, IMAGE_DIR
from app.services.enhance import get_aspect_ratio
from datetime import datetime
import os
import cloudinary.uploader

router = APIRouter()

@router.post("/generate/image-content")
def generate_imageAds(request: ImageRequest):
    client = genai.Client(api_key=GEMINI_API_KEY)

    ratio = get_aspect_ratio(request.platform)
    response = client.models.generate_images(
        model='imagen-4.0-generate-001',
        prompt=f"{request.prompt} (aspect ratio: {ratio})",
        config=types.GenerateImagesConfig(
            number_of_images= 1,
        )
    )
    # Only one image expected
    generated_image = response.generated_images[0]

    # Current time
    now = datetime.now()
    timestamp_str = now.strftime("%Y%m%d_%H%M%S")
    file_name = os.path.join(IMAGE_DIR, f"image_{timestamp_str}.png")

    # Save image
    generated_image.image.save(file_name)
    print(f"Generated image saved to {file_name}")

    #upload to cloudinary and get the url
    response = cloudinary.uploader.upload(file_name, resource_type="image")
    cloudinary_url = response.get("secure_url")
    print("cloudinary_url-----------", cloudinary_url)

    return {
        "message": "image generated successfully",
        "image_urls": cloudinary_url
    }