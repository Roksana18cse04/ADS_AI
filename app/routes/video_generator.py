from fastapi import APIRouter
from app.Schema import VideoRequest
from google import genai
from app.config import GEMINI_API_KEY, VVIDEO_DIR, IMAGE_DIR
from app.services.enhance import get_aspect_ratio
from datetime import datetime
import os
import cloudinary.uploader
import time
import logging
logger = logging.getLogger(__name__)


router = APIRouter()

@router.post("/generate/video-content")
def generate_video(request: VideoRequest):
    client = genai.Client(api_key=GEMINI_API_KEY)

    ratio = get_aspect_ratio(request.platform)
    word_count = len(request.prompt.split())
    if word_count > 2000:
        raise ValueError("Prompt exceeds the 2000 word limit.")

    # imagen = client.models.generate_images(
    #     model="imagen-4.0-generate-001",
    #     prompt=f"{request.prompt} aspect ratio: {ratio}",
    # )
    # generated_image = imagen.generated_images[0]
    # generated_image.image.save(os.path.join(IMAGE_DIR, f"image_{timestamp_str}.png"))


    # Step 2: Generate video with Veo 3 using the image.
    operation = client.models.generate_videos(
        model="veo-3.0-generate-001",
        prompt=f"{request.prompt} aspect ratio: {ratio}",
        # image=imagen.generated_images[0].image,
    )

    # Poll the operation status until the video is ready.
    while not operation.done:
        logger.info("Waiting for video generation to complete...")
        time.sleep(10)
        operation = client.operations.get(operation)

    # Download the video.
    video = operation.response.generated_videos[0]
    client.files.download(file=video.video)

    # Current datetime set as filename
    now = datetime.now()
    timestamp_str = now.strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(VVIDEO_DIR, f"video_{timestamp_str}.mp4")

    # download file
    video.video.save(output_path)
    print(f"Generated video saved to {output_path}")

    #upload to cloudinary and get the url
    response = cloudinary.uploader.upload(output_path, resource_type="video")
    cloudinary_url = response.get("secure_url")
    print("cloudinary_url-----------", cloudinary_url)

    return {
        "message": "video generated successfully",
        "video_urls": cloudinary_url
    }