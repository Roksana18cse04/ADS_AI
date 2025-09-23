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
from io import BytesIO
from PIL import Image
import cloudinary.uploader
import google.generativeai as genai
from app.config import GEMINI_API_KEY, IMAGE_DIR
from google import genai
from google.genai.errors import ClientError
client = genai.Client(api_key=GEMINI_API_KEY)
def create_image(prompt: str, images: list, output_prefix: str):
    """
    Generate images using Gemini API, save locally, and upload to Cloudinary.
    """
    cloudinary_urls = []

    # Convert PIL Images to bytes for Gemini input
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-image-preview",
            contents=[prompt] + images,
        )
    except ClientError as e:
        if e.status_code == 429:
            print("Quota exceeded. Retrying in 60s...")
            time.sleep(60)
            return generate_flyer_page(prompt, images, output_prefix)
        else:
            raise

    saved_files = []
    candidate = response.candidates[0]

    # Ensure candidate.content and parts exist
    if not getattr(candidate, "content", None) or not getattr(candidate.content, "parts", None):
        print("No image parts returned by Gemini.")
        return saved_files  # empty list

    i = 0
    for part in candidate.content.parts:
        if getattr(part, "inline_data", None) and getattr(part.inline_data, "data", None):
            image = Image.open(BytesIO(part.inline_data.data))
            if image.mode in ("P", "RGBA"):
                image = image.convert("RGB")
            filename = f"{output_prefix}_{i}.png"
            image.save(filename)
            saved_files.append(filename)
            print(f"Saved generated image: {filename}")
            i += 1
        elif getattr(part, "text", None):
            print("Text output:", part.text)

    return saved_files


def build_prompt(ads_features):
    """
    Build platform-specific image ad prompt with dynamic style and CTA.
    """
    platform = ads_features.get("platform", "Facebook")
    title = ads_features.get("title", "")
    objective = ads_features.get("objective", "")
    location = ads_features.get("audience", {}).get("location", "")
    
    platform_prompts = {
        "Facebook": f"Create a clean and engaging Facebook ad banner for '{title}' targeting {location}. Include logo and product image. Focus on conversions.",
        "Instagram": f"Generate a visually appealing Instagram ad for '{title}' highlighting {objective}. Include logo and product image with trendy style.",
        "TikTok": f"Create a TikTok-friendly vertical ad for '{title}'. Include dynamic visuals, logo and product image, with a fun and trendy style.",
        "Google": f"Generate a Google display ad image for '{title}' in professional style. Include product image and logo."
    }

    return platform_prompts.get(platform, platform_prompts["Facebook"])


# ------------------- Example Usage -------------------
ads_features = {
    "title": "Dove Shampoo: Nourishment Your Hair Deserves",
    "objective": "Sales",
    "platform": "Facebook",
    "ad_type": "Video Ad",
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

# Load user image


from io import BytesIO
from PIL import Image

# Load images
logo_img = Image.open("logo.jpg")
product_img = Image.open("image.png")

# Convert images to bytes and store in a list
image_contents = []
for img in [logo_img, product_img]:
    buffer = BytesIO()
    img.save(buffer, format="PNG")  # Convert to PNG bytes
    buffer.seek(0)
    image_contents.append({
        "type": "image",
        "image_bytes": buffer.read()
    })

# Build prompt
prompt = build_prompt(ads_features)
contents = [
    prompt,          # Text prompt
    logo_img,        # PIL Image
    product_img      # PIL Image
]

# Generate ad images
result = create_image(
    contents,
    output_prefix=f"{ads_features['platform'].lower()}_ad"
)

print("Generated local image paths:", result["local_paths"])
print("Cloudinary URLs:", result["cloudinary_urls"])
