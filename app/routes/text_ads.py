from fastapi import APIRouter
from app.services.text_ads_generator import generate_text_ads

router = APIRouter()

@router.post("/generate/text")
def generate_textAds(prompt: str):
    ad_text = generate_text_ads(prompt)
    return {"generated_ad": ad_text}