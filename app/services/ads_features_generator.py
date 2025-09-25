
import os
import json
from app.config import GEMINI_API_KEY
from app.services.response_correction import extract_json_from_llm
import requests
import google.generativeai as genai 
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

import pycountry

def enrich_country_info(country_name: str):
    """
    Takes a country name (string) from Gemini and returns
    a dict with country_name, country_code (ISO-2) and numeric ID.
    """
    if not country_name:
        return None

    country = (
        pycountry.countries.get(name=country_name)
        or pycountry.countries.get(official_name=country_name)
        or pycountry.countries.get(alpha_2=country_name)
        or pycountry.countries.get(alpha_3=country_name)
    )
    if country:
        return {
            "country_name": country.name,
            "country_code_alpha_2": country.alpha_2,
            "country_code_alpha_3": country.alpha_3,
            "country_id": country.numeric  # ISO 3166-1 numeric code
        }
    else:
        # fallback: just return the name if not found
        return {"country_name": country_name, "country_code_alpha_2": None, "country_code_alpha_3": None, "country_id": None}


def generate_ad_features(extracted_data, prompt,platform, company_info):
    """
    Uses Google Gemini API to generate ad campaign features JSON.
    """
    # Define platform-specific ad types
    platform_ad_types = {
        "Google": ["Search Ads", "Shopping Ads", "App Campaigns"],
        "Facebook": ["Reach", "Brand Awareness", "Traffic Ads", "Messages"],
        "Instagram": ["Reach", "Brand Awareness", "Traffic Ads", "Messages"],
        "TikTok": ["In-Feed Ads", "Branded Effects", "Branded Hashtag Challenge"],
        "LinkedIn": ["Sponsored Content", "Sponsored Messaging", "Text Ads", "Job Ads", "Video Ads"]
    }

    # Default to generic types if platform not recognized
    ad_type_list = platform_ad_types.get(platform, [
        "Image Ad", "Interactive Ad", "Slideshow Ad", "Text Ad", "Dynamic Ad", "Video Ad", "Story Ad", "Shopping Ad"
    ])

    #  Instruction to Gemini
    system_prompt = f"""
You are an AI ad campaign strategist. You will receive a company description, campaign goal, and optional audience details. 
Based on the user prompt, return a JSON object with the following structure:

- title: A compelling ad headline.
- objective: Choose the most suitable from:
  ["Brand Awareness", "Lead Generation", "Sales", "Engagement"]
- platform: {platform}  # Use ONLY the user-provided platform
  [e.g : "Facebook", "Google", "LinkedIn", "TikTok",  "Twitter"]
- ad_type: Pick the best ad type for the objective and platform from:
  {ad_type_list}
- budget_schedule:
    - daily_budget (in USD)
    - total_budget (in USD)
    - campaign_duration (in days)
- audience:
    - location (only country name, no city or region)
    - age_range
    - gender (Male, Female, All)
    - interests (list of up to 5)

When suggesting budgets, use these approximate daily budget ranges based on the audience location's country income level:

- Low-income countries (e.g., Bangladesh, Nepal): $1 - $10 per day
- Lower-middle income countries (e.g., India, Indonesia): $5 - $30 per day
- Upper-middle income countries (e.g., Brazil, China): $10 - $100 per day
- High-income countries (e.g., USA, Germany): $50 - $500+ per day

Suggest a campaign duration in days appropriate for the campaign's objective, budget, and platform.

Typical campaign durations:
- Short campaigns: 7 to 14 days (e.g., flash sales, events)
- Medium campaigns: 15 to 30 days (most standard campaigns)
- Long campaigns: 30 to 90 days (brand awareness, ongoing promotions)

If any audience information is provided by the user, preserve it and intelligently fill in missing parts.

Respond ONLY with a valid JSON object matching this structure. Do not add any explanations or extra text.
"""

    # 👤 User prompt we pass to Gemini
    user_input = f"""
    Company Info & Goal: {company_info}
    Ad Prompt: {prompt}
    Audience (if provided): {extracted_data.get('audience', 'Not provided')}
 """
    try:
        final_prompt = system_prompt + "\n" + user_input
        model = genai.GenerativeModel("gemini-2.5-flash")
        # Use responses.generate instead of chat.completions.create
        response = model.generate_content(
            final_prompt,
            generation_config=genai.types.GenerationConfig(
                response_mime_type="application/json"  # ✅ forces JSON output
            )
        )
        print("---------------",response)

        raw_content = response.text.strip()
        print("---------------",raw_content)

        # Extract text safely
        text = response.candidates[0].content.parts[0].text

        # Attempt to parse JSON
        try:
            result = extract_json_from_llm(text)
            # enrich the audience.location field
            audience = result.get("audience", {})
            location_val = audience.get("location")

            # handle string or list
            if isinstance(location_val, list):
                enriched_locations = [enrich_country_info(loc) for loc in location_val]
                result["audience"]["location"] = enriched_locations
            else:
                enriched_location = enrich_country_info(location_val)
                result["audience"]["location"] = enriched_location

        except Exception:
            try:
                result = json.loads(text)
            except Exception:
                result = {"raw_text": text}

        return result

    except Exception as e:
        return {"error": f"Gemini API error: {str(e)}"}


# Example test run
if __name__ == "__main__":
    sample_data = {"audience": {"location": "Bangladesh"}}
    company_info = "Roksana Akter Haircare, goal: boost shampoo sales"
    prompt = "Generate a catchy ad for our new haircare product"
    result = generate_ad_features(sample_data, prompt, "Facebook", company_info)
    print(result)