import json
from urllib import response
from fastapi import APIRouter, UploadFile, File, Form
from app.services.veo3 import generate_video
import tempfile
import os
from typing import List, Optional, Union
import logging


router = APIRouter()
logger = logging.getLogger(__name__)
from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY

def enhance_video_prompt(prompt, ads_features):
    
    full_prompt = prompt + "\n\n" + json.dumps(ads_features)
    client = genai.Client(api_key=GEMINI_API_KEY)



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


@router.post("/generate/video")
async def generate_videoAds(
    prompt: Optional[str] = Form(...),
    title: Optional[str] = Form(...),
    objective: Optional[str] = Form(...),
    platform: Optional[str] = Form(...),
    ad_type: Optional[str] = Form(...),

    location: Optional[str] = Form(...),

    campaign_duration: Optional[int] = Form(...),
    daily_budget: Optional[float] = Form(...),
    total_budget: Optional[float] = Form(...),

    age_range: Optional[str] = Form(None),
    gender: Optional[str] = Form(None),
    interests: Optional[str] = Form(None),

    product_image: Union[UploadFile, str, None] = File(None),  # optional
    logo_image: Union[UploadFile, str, None] = File(None)      # optional
):
    


    # Save uploaded files temporarily
    product_path = None
    logo_path = None

    ads_features = {
        "title": title,
        "objective": objective,
        "platform": platform,
        "ad_type": ad_type,

        "budget_schedule": {
            "campaign_duration": campaign_duration,
            "daily_budget": daily_budget,
            "total_budget": total_budget
        },
        "audience": {
            "age_range": age_range,
            "gender": gender,
            "interests": interests.split(",") if interests else [],
            "location": location
        },
    }

    prompt = enhance_video_prompt(prompt, ads_features)

    # return {
    #     "enhanced_prompt": prompt
    # }

    if product_image:
        logger.info(f"Received product image: {product_image.filename}")
        suffix = os.path.splitext(product_image.filename)[1] or ".png"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(product_image.file.read())
            product_path = tmp.name

    if logo_image:
        logger.info(f"Received logo image: {logo_image.filename}")
        suffix = os.path.splitext(logo_image.filename)[1] or ".png"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(logo_image.file.read())
            logo_path = tmp.name

    # Generate video
    url = generate_video(
        prompt,
        ads_features,
        product_image=product_path,
        logo_image=logo_path
    )

    if logo_path and os.path.exists(logo_path):
        pass 
    

    # Optional: delete temp files
    if product_path and os.path.exists(product_path):
        os.remove(product_path)
    if logo_path and os.path.exists(logo_path):
        os.remove(logo_path)

    return {
        "message": "Video ad generated successfully",
        "video_url": url
    }
