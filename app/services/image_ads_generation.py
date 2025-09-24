# from google import genai
# from google.genai import types
# from app.config import GEMINI_API_KEY, IMAGE_DIR
# from app.services.enhance import enhance_image_prompt
# from datetime import datetime
# import os
# import cloudinary.uploader

# def image_ads_generate(request):
#     client = genai.Client(api_key=GEMINI_API_KEY)

#     enhance_prompt = enhance_image_prompt(request.prompt)
#     response = client.models.generate_images(
#         model='imagen-4.0-generate-001',
#         prompt=enhance_prompt,
#         config=types.GenerateImagesConfig(
#             number_of_images= 1,
#         )
#     )
#     # Only one image expected
#     generated_image = response.generated_images[0]

#     now = datetime.now()
#     timestamp_str = now.strftime("%Y%m%d_%H%M%S")
#     file_name = os.path.join(IMAGE_DIR, f"image_{timestamp_str}.png")

#     # Save image
#     generated_image.image.save(file_name)
#     print(f"Generated image saved to {file_name}")

#     #upload to cloudinary and get the url
#     response = cloudinary.uploader.upload(file_name, resource_type="image")
#     cloudinary_url = response.get("secure_url")
#     print("cloudinary_url-----------", cloudinary_url)

#     return cloudinary_url
import os
import time
from io import BytesIO
from PIL import Image
import cloudinary.uploader
import google.generativeai as genai
from app.config import GEMINI_API_KEY, IMAGE_DIR

# ---------------- Gemini Setup ----------------
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash-image-preview")


# ---------------- Helper: Encode PIL -> Gemini format ----------------
def pil_to_gemini_format(image: Image.Image):
    """
    Convert PIL image to Gemini inline_data format.
    """
    buf = BytesIO()
    image.save(buf, format="PNG")
    return {
        "mime_type": "image/png",
        "data": buf.getvalue()
    }


# ---------------- Image Generation ----------------
def create_image(prompt: str, images: list, output_prefix: str):
    """
    Generate images using Gemini API, save locally, and upload to Cloudinary.
    """
    cloudinary_urls = []
    saved_files = []

    try:
        response = model.generate_content([prompt] + images)
    except Exception as e:
        print(f"Error generating image: {e}")
        time.sleep(10)
        return {"local_paths": saved_files, "cloudinary_urls": cloudinary_urls}

    # Gemini response parsing
    candidate = response.candidates[0]
    if not getattr(candidate, "content", None) or not getattr(candidate.content, "parts", None):
        print("No image parts returned by Gemini.")
        return {"local_paths": saved_files, "cloudinary_urls": cloudinary_urls}

    for i, part in enumerate(candidate.content.parts):
        if getattr(part, "inline_data", None) and getattr(part.inline_data, "data", None):
            image = Image.open(BytesIO(part.inline_data.data))
            if image.mode in ("P", "RGBA"):
                image = image.convert("RGB")
            filename = os.path.join(IMAGE_DIR, f"{output_prefix}_{i}.png")
            image.save(filename)
            saved_files.append(filename)
            print(f"✅ Saved generated image: {filename}")

            # Upload to Cloudinary
            upload_result = cloudinary.uploader.upload(filename)
            cloudinary_urls.append(upload_result.get("secure_url"))

        elif getattr(part, "text", None):
            print("Text output:", part.text)

    return {"local_paths": saved_files, "cloudinary_urls": cloudinary_urls}


# ---------------- Prompt Builder ----------------
def build_prompt(ads_features):
    """
    Build a dynamic, platform-optimized image ad generation prompt.
    Adapts for platform, objective, ad type, and audience details.
    """
    platform = ads_features.get("platform", "generic platform")
    title = ads_features.get("title", "your campaign")
    objective = ads_features.get("objective", "Brand Awareness")
    ad_type = ads_features.get("ad_type", "Image Ad")
    
    audience = ads_features.get("audience", {})
    location = audience.get("location", "global")
    age_range = audience.get("age_range", "all ages")
    gender = audience.get("gender", "all")
    interests = ", ".join(audience.get("interests", [])) or "general interests"
    
    system_prompt = f"""
You are a creative AI image ad generator. Your task is to generate **high-quality, platform-optimized ads**.

Campaign Details:
- Title: {title}
- Objective: {objective}  # e.g., Brand Awareness, Lead Generation, Sales, Engagement
- Ad Type: {ad_type}
- Target Audience: {gender}, ages {age_range}, located in {location}
- Interests: {interests}
- Platform: {platform}

Creative Instructions:
1. Design visually engaging and brand-consistent ads that align with the objective.
2. Showcase the product naturally; integrate logo and product images if provided.
3. Generate multiple aspect ratios optimized for {platform}:
   • Square (1:1) for feed posts
   • Vertical (9:16) for stories/reels
   • Horizontal (16:9) for banners or video thumbnails
4. Make visuals attention-grabbing and scroll-stopping, following {platform}’s style.
5. Include subtle, effective Call-to-Actions relevant to the campaign objective:
   - Brand Awareness → "Discover More", "Learn More"
   - Lead Generation → "Sign Up Now", "Get Started"
   - Sales → "Shop Now", "Limited Offer"
   - Engagement → "Comment Below", "Join the Conversation"
6. Keep text minimal and readable; focus on imagery.
7. Adapt ad tone and style according to the platform and objective.
8. Ensure professional, realistic, and high-converting visuals suitable for paid {platform} campaigns.
"""
    return system_prompt.strip()


# ---------------- Main Pipeline ----------------
def image_ads_create(ad_features: dict, logo_path: str = None, product_path: str = None):
    images = []
    if logo_path:
        with Image.open(logo_path) as img:
            images.append(pil_to_gemini_format(img))
    if product_path:
        with Image.open(product_path) as img:
            images.append(pil_to_gemini_format(img))

    prompt = build_prompt(ad_features)
    ads_im = create_image(prompt, images, output_prefix=ad_features["platform"].lower())
    return ads_im


# ---------------- Example Usage ----------------
if __name__ == "__main__":
    ads_features = {
        "title": "Dove Shampoo: Nourishment Your Hair Deserves",
        "objective": "Sales",
        "platform": "Facebook",
        "ad_type": "Image Ad",
        "budget_schedule": {
            "daily_budget": 150,
            "total_budget": 4500,
            "campaign_duration": 30
        },
        "audience": {
            "location": "United States",
            "age_range": "18-65+",
            "gender": "Female",
            "interests": [
                "Beauty & Personal Care",
                "Hair Care",
                "Women's Empowerment",
                "Self-care",
                "Healthy Lifestyle"
            ]
        }
    }

    result = image_ads_create(ads_features, logo_path=None, product_path="image.png")

    print("Generated local image paths:", result["local_paths"])
    print("Cloudinary URLs:", result["cloudinary_urls"])
