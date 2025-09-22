import random
from typing import Dict

def get_aspect_ratio(platform: str) -> str:
    """
    Decide aspect ratio based on platform.
    Works for both images and videos.
    """
    platform = platform.lower()
    if "instagram" in platform or "tiktok" in platform:
        return "9:16"  # portrait
    elif "youtube" in platform or "google" in platform:
        return "16:9"  # widescreen
    elif "facebook" in platform or "linkedin" in platform:
        return "1:1"   # square
    else:
        return "16:9"  # default fallback

def trim_meta(core_meta: str, user_section: str, max_chars: int) -> str:
    """
    Trim metadata section to ensure the total length stays within max_chars,
    while preserving the user section completely.
    """
    space_for_user = len(user_section)
    space_for_meta = max_chars - space_for_user
    if space_for_meta <= 0:
        # User section itself exceeds limit, just truncate user section
        return user_section[:max_chars]
    return core_meta[:space_for_meta]

def enhance_image_prompt(user_prompt: str, ads_features: Dict, max_chars: int = 2000) -> str:
    """
    Enhances a user prompt for generating professional image ads with product identity and optional tagline.
    """
    # Extract features with defaults
    title = ads_features.get("title", "product")
    objective = ads_features.get("objective", "promotional campaign")
    brand_tone = ads_features.get("brand_tone", "modern and professional")
    platform = ads_features.get("platform", "social media")
    ad_type = ads_features.get("ad_type", "digital ad")
    audience = ads_features.get("audience", {}).get("location", "global")
    tagline = ads_features.get("tagline", f"Experience the best of {title}!")  # Optional promotional quote
    logo_included = ads_features.get("logo_included", True)

    # Random stylistic elements
    styles = ["cinematic", "editorial", "minimalist", "luxury", "vibrant", "colorful", "fashion-inspired"]
    lighting = ["soft natural light", "studio lighting", "golden hour", "high contrast"]
    composition = ["close-up", "wide shot", "dynamic angles", "rule of thirds"]

    chosen_style = random.choice(styles)
    chosen_lighting = random.choice(lighting)
    chosen_composition = random.choice(composition)

    # Build prompt emphasizing product identity and tagline
    enhanced_prompt = (
        f"Create a {ad_type} featuring '{title}' prominently, clearly showing the product. "
        f"{'Include the brand logo and packaging.' if logo_included else ''} "
        f"The campaign objective is {objective}. "
        f"Visual style: {brand_tone}, {chosen_style}, {chosen_lighting}, {chosen_composition}. "
        f"Highlight the product's key features and benefits in an eye-catching, professional way. "
        f"Optionally include the tagline: '{tagline}'. "
        f"Ensure it is suitable for {platform}. "
    )

    # Include user's idea
    user_section = f"User idea: {user_prompt.strip()}."
    total_prompt = enhanced_prompt + " " + user_section

    # Trim if exceeds max_chars
    if len(total_prompt) > max_chars:
        excess = len(total_prompt) - max_chars
        user_section = user_section[:-excess]
        total_prompt = enhanced_prompt + " " + user_section

    return total_prompt


def enhance_video_prompt(video_idea: str, ads_features: Dict, max_chars=2000) -> str:
    """
    Enhances video prompt for Veo 3 ads generation with cinematic style, camera moves, effects, music,
    and ensures the video ends with product highlight and a promotional quote.
    """
    # Extract ad metadata
    title = ads_features.get("title", "")
    objective = ads_features.get("objective", "")
    platform = ads_features.get("platform", "")
    ad_type = ads_features.get("ad_type", "promotional")
    audience = ads_features.get("audience", {}).get("location", "global")
    brand_tone = ads_features.get("brand_tone", "modern and professional")
    tagline = ads_features.get("tagline", f"Experience the best of {title}!")  # default quote

    # Randomized cinematic elements
    styles = ["cinematic", "editorial", "modern", "artistic", "fashion-inspired", "minimalist luxury", "vivid pop-art"]
    camera_moves = ["gimbal shots", "dolly zooms", "360-degree pans", "crane shots", "macro close-ups", "slow-motion reveals"]
    effects = ["glittering overlays", "sparkling particles", "bokeh effects", "lens flares", "soft focus glows", "color bursts"]
    music_vibes = ["energetic pop", "elegant orchestral", "modern electronic", "dreamy ambient", "uplifting cinematic"]

    chosen_style = random.choice(styles)
    chosen_camera = random.choice(camera_moves)
    chosen_effect = random.choice(effects)
    chosen_music = random.choice(music_vibes)

    # Build prompt sections
    visual_section = (
        f"Create a highly polished, {chosen_style} video ads. "
        f"Visuals should be vibrant, luxurious, and filled with {chosen_effect}. "
        f"Use professional lighting, soft focus, and smooth, seamless transitions, including {chosen_camera}. "
    )
    product_section = f"Highlight '{title}' for {audience} audience in a {ad_type} campaign aimed at {objective.lower()}."
    style_section = f"Overall tone: {brand_tone}. Background music: {chosen_music}."
    
    user_section = f"Video idea: {video_idea.strip()}."

    # Ending with product showcase + promotional quote
    ending_section = f"End the video by prominently showing the product '{title}' with the tagline: '{tagline}'. Make it visually memorable."

    # Compose full prompt
    full_prompt = f"{visual_section} {product_section} {style_section} {user_section} {ending_section}"

    # Trim if exceeds max_chars
    if len(full_prompt) > max_chars:
        excess = len(full_prompt) - max_chars
        user_section = user_section[:-excess]
        full_prompt = f"{visual_section} {product_section} {style_section} {user_section} {ending_section}"

    return full_prompt
