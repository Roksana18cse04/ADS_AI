from fastapi import APIRouter, Form, File, UploadFile, Depends
from typing import Optional, Union
import os
import shutil
import json
import uuid

from app.services.image_ads_generation import image_ads_create

router = APIRouter(prefix="/image_ads", tags=["Image Ads"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def save_upload(file: UploadFile) -> str:
    """
    Save uploaded file to UPLOAD_DIR with unique name.
    """
    ext = os.path.splitext(file.filename)[1]
    unique_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return file_path


@router.post("/generate")
async def generate_ads(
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
    """
    Generate AI ads with optional logo and product image uploads.
    """
    logo_path, product_path = None, None
    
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
    # Save logo if uploaded
    if logo_image:
        logo_path = save_upload(logo_image)

    # Save product image if uploaded
    if product_image:
        product_path = save_upload(product_image)

    # Generate ads
    result = image_ads_create(
        ads_features,
        logo_path=logo_path,
        product_path=product_path,
    )
    
    

    return {
        "cloudinary_urls": result.get("cloudinary_urls", [])
    }
