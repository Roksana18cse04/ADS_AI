from fastapi import APIRouter, File, UploadFile
from app.Schema import ImageAdsRequest
from app.services.image_ads_generation import image_ads_generate


router = APIRouter()

@router.post("/generate/image")
def generate_imageAds(
    request: ImageAdsRequest,
    # product_image: UploadFile = File(None),  # optional file
    # logo_image: UploadFile = File(None),     # optional file
):
    url = image_ads_generate(request)

    return {
        "message": "image ads generated successfully",
        "image_urls": url
    }