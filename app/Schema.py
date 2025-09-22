from pydantic import BaseModel
from typing import Dict, Any

class AdRequest(BaseModel):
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
    prompt: str
    ads_features: Dict[str, Any]

# class ChatRequest(BaseModel):
#     userId: str
#     prompt: str
#     token: str
class ChatRequest(BaseModel):
    sessionId: str      # unique session identifier
    prompt: str         # user question/input
    token: str 
    
class ImageRequest(BaseModel):
    prompt: str
    platform: str

class VideoRequest(BaseModel):
    prompt: str = "Create a catchy ad campaign for a whitening toothpaste called Pepsudent"
    platform: str = "instagram"
