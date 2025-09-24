from pydantic import BaseModel
from typing import Dict, Any,Optional

class AdRequest(BaseModel):
    platform:str="Facebook"
    company_info: str = "Dove shampoo is a product of Unilever, a multinational consumer goods company that owns Dove as one of its brands. Unilever has positioned Dove as a global symbol of real beauty, focusing on authenticity and empowering real women in its advertising and products, including shampoo.  "
    prompt: str = "create an ad for Dove Shampoo with a tagline 'Nourishment your hair deserves."

class VideoAdsRequest(BaseModel):
    prompt: str = "Create a catchy ad campaign for a whitening toothpaste called Pepsudent"
    ads_features: Dict[str, Any] = {
        "title": "Experience the Power of White with Pepsudent!",
        "objective": "Brand Awareness",
        "platform": "Facebook",
        "ad_type": "Video Ad",
        "budget_schedule": {
        "daily_budget": 100,
        "total_budget": 3000,
        "campaign_duration": 30
        },
        "audience": {
        "location": "All",
        "age_range": "18-65",
        "gender": "All",
        "interests": [
            "Health & Wellness",
            "Personal Care",
            "Dental Care",
            "Lifestyle",
            "Beauty & Skincare"
        ]
        }
    }


class ImageAdsRequest(BaseModel):
    ads_features: Dict[str, Any]

# -------------------- Pydantic Schema --------------------
class ChatRequest(BaseModel):
    prompt: str
    token: str
    sessionId: Optional[str] = None  # optional, create new session if not provided


class ChatResponse(BaseModel):
    prompt: str
    answer: str    # rename aiAnswer -> answer
    sessionId: str
   
class ImageRequest(BaseModel):
    prompt: str
    platform: str

class VideoRequest(BaseModel):
    prompt: str = "Create a catchy ad campaign for a whitening toothpaste called Pepsudent"
    platform: str = "instagram"
