# import os
# import json
# import requests
# from dotenv import load_dotenv
# from app.config import GEMINI_API_KEY
# from app.services.response_correction import extract_json_from_llm

# load_dotenv()

# import google.generativeai as genai 
# genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
# def generate_text_ads(extract_info, ad_features) -> str:
#     """
#     Generate a catchy and persuasive ad text based on structured ad features.
#     Expected keys in ad_features:
#       - title
#       - objective
#       - platform
#       - ad_type
#       - audience (dict with location, age_range, gender, interests)
#       - tone (optional, e.g. 'friendly', 'professional')
#       - product_name (optional)
#     """

#     tone = extract_info.get("tone", "persuasive and engaging")
#     product_name = extract_info.get("product_name", ad_features.get("title", "your product"))
#     audience = ad_features.get("audience", {})

#     # Build audience description
#     audience_desc_parts = []
#     if "location" in audience and audience["location"]:
#         audience_desc_parts.append(audience["location"])
#     if "age_range" in audience and audience["age_range"]:
#         audience_desc_parts.append(f"aged {audience['age_range']}")
#     if "gender" in audience and audience["gender"] and audience["gender"].lower() != "all":
#         audience_desc_parts.append(audience["gender"])
#     if "interests" in audience and audience["interests"]:
#         audience_desc_parts.append("interested in " + ", ".join(audience["interests"]))
#     audience_desc = " ".join(audience_desc_parts) if audience_desc_parts else "a broad audience"

#     # Prompt for Gemini
#     ad_prompt = (
#         f"Write a {tone} advertisement for a product named '{product_name}', "
#         f"targeting {audience_desc}. The ad should be catchy, persuasive, and suitable for a "
#         f"{ad_features.get('platform', 'social media')} {ad_features.get('ad_type', 'ad')} campaign. "
#         f"The campaign objective is {ad_features.get('objective', 'to promote the product')}. "
#         f"**Do not modify or rephrase the product name '{product_name}'. Use it exactly as it is.** "
#         f"Keep it concise and engaging."
#     )

#     # Gemini REST API endpoint
#     model = genai.GenerativeModel("gemini-2.5-flash")
#     # Use responses.generate instead of chat.completions.create
#     response = model.generate_content(
#         ,
#         generation_config=genai.types.GenerationConfig(
#             response_mime_type="application/json"  # ✅ forces JSON output
#         )
#     )
#     url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
#     params = {"key": GEMINI_API_KEY}

#     payload = {
#         "contents": [{"parts": [{"text": ad_prompt}]}],
#         "generationConfig": {
#             "temperature": 0.8,
#             "maxOutputTokens": 300,
#         },
#     }

#     try:
#         resp = requests.post(url, headers=headers, params=params, json=payload, timeout=60)
#         resp.raise_for_status()
#         data = resp.json()

#         #  Debug: log full response (can remove later in prod)
#         print("Raw Gemini response:", json.dumps(data, indent=2))

#         # Extract text safely
#         text = None
#         if "candidates" in data and len(data["candidates"]) > 0:
#             candidate = data["candidates"][0]

#             # Case 1: structured response with content/parts
#             if "content" in candidate and "parts" in candidate["content"]:
#                 parts = candidate["content"]["parts"]
#                 if parts and "text" in parts[0]:
#                     text = parts[0]["text"]

#             # Case 2: direct content.text field
#             elif "content" in candidate and "text" in candidate["content"]:
#                 text = candidate["content"]["text"]

#             # Case 3: plain output key
#             elif "output" in candidate:
#                 text = candidate["output"]

#         if not text:
#             # Save response for debugging
#             with open("gemini_raw_response.json", "w", encoding="utf-8") as f:
#                 json.dump(data, f, indent=2, ensure_ascii=False)
#             raise KeyError("No text field found in Gemini response")

#         # Try parsing JSON if your helper expects JSON
#         try:
#             result = extract_json_from_llm(text)
#         except Exception:
#             result = text

#         return result

#     except requests.exceptions.RequestException as e:
#         print(f"Gemini API error: {e}")
#         return f"Error: Could not generate ad text. Because of {e}"
import os
import json
from dotenv import load_dotenv
from app.config import GEMINI_API_KEY
from app.services.response_correction import extract_json_from_llm
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

def generate_text_ads(extract_info, ad_features) -> str:
    """
    Generate a catchy ad text based on ad features.
    Returns the generated text or parsed JSON if applicable.
    """

    tone = extract_info.get("tone", "persuasive and engaging")
    product_name = extract_info.get("product_name", ad_features.get("title", "your product"))
    audience = ad_features.get("audience", {})

    # Build audience description
    audience_desc_parts = []
    # location might be dict or list of dicts
    location_val = audience.get("location")
    if isinstance(location_val, dict):
        audience_desc_parts.append(location_val.get("country_name", ""))
    elif isinstance(location_val, list):
        names = [loc.get("country_name", "") for loc in location_val]
        audience_desc_parts.append(", ".join(names))

    if "age_range" in audience and audience["age_range"]:
        audience_desc_parts.append(f"aged {audience['age_range']}")
    if "gender" in audience and audience["gender"] and audience["gender"].lower() != "all":
        audience_desc_parts.append(audience["gender"])
    if "interests" in audience and audience["interests"]:
        audience_desc_parts.append("interested in " + ", ".join(audience["interests"]))

    audience_desc = " ".join(audience_desc_parts) if audience_desc_parts else "a broad audience"
    
    # if "location" in audience and audience["location"]:
    #     audience_desc_parts.append(audience["location"])
    # if "age_range" in audience and audience["age_range"]:
    #     audience_desc_parts.append(f"aged {audience['age_range']}")
    # if "gender" in audience and audience["gender"] and audience["gender"].lower() != "all":
    #     audience_desc_parts.append(audience["gender"])
    # if "interests" in audience and audience["interests"]:
    #     audience_desc_parts.append("interested in " + ", ".join(audience["interests"]))
    # audience_desc = " ".join(audience_desc_parts) if audience_desc_parts else "a broad audience"

    # Build the prompt
    ad_prompt = (
        f"Write a {tone} advertisement for a product named '{product_name}', "
        f"targeting {audience_desc}. The ad should be catchy, persuasive, and suitable for a "
        f"{ad_features.get('platform', 'social media')} {ad_features.get('ad_type', 'ad')} campaign. "
        f"The campaign objective is {ad_features.get('objective', 'to promote the product')}. "
        f"**Do not modify or rephrase the product name '{product_name}'. Use it exactly as it is.** "
        f"Keep it concise and engaging."
    )

    try:
        model = genai.GenerativeModel("gemini-2.5-flash")
        # Use responses.generate instead of chat.completions.create
        response = model.generate_content(
            ad_prompt,
            generation_config=genai.types.GenerationConfig(
                response_mime_type="application/json"  # ✅ forces JSON output
            )
        )
        print("---------------",response)

        raw_content = response.text.strip()
        print("---------------",raw_content)

        # Extract the generated text
        text = response.candidates[0].content.parts[0].text

        # Try parsing JSON if expected
        try:
            result = extract_json_from_llm(text)
        except Exception:
            result = text

        return result

    except Exception as e:
        print(f"Gemini API error: {e}")
        return f"Error: Could not generate ad text due to: {e}"
