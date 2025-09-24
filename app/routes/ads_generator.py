from fastapi import APIRouter
from app.services.ads_features_generator import generate_ad_features
from app.services.text_ads_generator import generate_text_ads
from app.Schema import AdRequest
import json
import os

import google.generativeai as genai 
from dotenv import load_dotenv
load_dotenv()

router = APIRouter()
 # ✅ import the Gemini SDK

# Initialize Gemini client
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

def interpret_prompt(prompt: str) -> dict:
    instruction = (
        "Extract the product name, audience, and tone from this user prompt. "
        "Respond in valid JSON format using these exact keys: product_name, audience, tone.\n\n"
        f"Prompt: \"{prompt}\""
    )
    model = genai.GenerativeModel("gemini-2.5-flash")
    # Use responses.generate instead of chat.completions.create
    response = model.generate_content(
        instruction,
        generation_config=genai.types.GenerationConfig(
            response_mime_type="application/json"  # ✅ forces JSON output
        )
    )

    raw_content = response.text.strip()
    try:
        extracted = json.loads(raw_content)
        print("Extracted from prompt:", extracted)
        return extracted
    except json.JSONDecodeError:
        print("[ERROR] Failed to parse response as JSON:", raw_content)
        raise ValueError("Invalid response format from model")

    
@router.post("/generate/")
def generate_Ads(request: AdRequest):
    extract_info = interpret_prompt(request.prompt)
    ad= generate_ad_features(extract_info, request.prompt, request.platform,request.company_info)
    print("==========================",ad)
    text_ads = generate_text_ads(extract_info, ad)
    return {
        "ads_features": ad,
        "text_ads": text_ads
    }