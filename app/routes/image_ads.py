from fastapi import APIRouter, File, UploadFile
from app.Schema import ImageAdsRequest

import os
import shutil
from typing import Optional, Dict, Any

from fastapi import APIRouter, UploadFile, File, Form, Depends
import json

from app.services.image_ads_generation import image_ads_create

router = APIRouter(prefix="/image_ads", tags=["Image Ads"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Dependency to parse ads_features from Form
def parse_ads_features(ads_features: str = Form(...)):
    try:
        return ImageAdsRequest(ads_features=json.loads(ads_features))
    except Exception as e:
        raise ValueError(f"Invalid ads_features JSON: {e}")


@router.post("/generate")
async def generate_ads(
    request: ImageAdsRequest = Depends(parse_ads_features),
    logo: Optional[UploadFile] = File(None, description="Optional logo file"),
    product: Optional[UploadFile] = File(None, description="Optional product image file"),
):
    """
    Generate AI ads with optional logo and product image uploads.
    """

    logo_path, product_path = None, None

    # Save logo if uploaded
    if logo:
        logo_path = os.path.join(UPLOAD_DIR, logo.filename)
        with open(logo_path, "wb") as buffer:
            shutil.copyfileobj(logo.file, buffer)

    # Save product if uploaded
    if product:
        product_path = os.path.join(UPLOAD_DIR, product.filename)
        with open(product_path, "wb") as buffer:
            shutil.copyfileobj(product.file, buffer)

    # Generate ads
    result = image_ads_create(
        request.ads_features,
        logo_path=logo_path,
        product_path=product_path,
    )

    return {
        "ads_features": request.ads_features,
        "local_paths": result.get("local_paths", []),
        "cloudinary_urls": result.get("cloudinary_urls", [])
    }
