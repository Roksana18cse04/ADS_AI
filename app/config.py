
import os
from dotenv import load_dotenv
load_dotenv(override=True)

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
OPENAI_API_KEY=os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")
RUNWAYML_API_KEY=os.getenv("RUNWAYML_API_KEY")


import cloudinary
cloudinary.config(
    cloud_name = os.getenv("CLOUD_NAME"),  
    api_key = os.getenv("API_KEY"),  
    api_secret = os.getenv("API_SECRET")  
)


# Base directory of the project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Generate data dir for veo 3
VEO_DIR = os.path.join(BASE_DIR, "Veo-Data")
os.makedirs(VEO_DIR, exist_ok=True)
IMAGE_DIR= os.path.join(VEO_DIR, "images")
os.makedirs(IMAGE_DIR, exist_ok=True)
VVIDEO_DIR = os.path.join(VEO_DIR, "videos")
os.makedirs(VVIDEO_DIR, exist_ok=True)


# Generate data dir for runwayml
GDATA_DIR = os.path.join(BASE_DIR, "Generate-Data")
os.makedirs(GDATA_DIR, exist_ok=True)
GIMAGE_DIR= os.path.join(GDATA_DIR, "images")
os.makedirs(GIMAGE_DIR, exist_ok=True)
GVIDEO_DIR = os.path.join(GDATA_DIR, "videos")
os.makedirs(GVIDEO_DIR, exist_ok=True)


# Main data directory
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Directory to store generated music clips
MUSIC_DIR = os.path.join(DATA_DIR, "music_clips")
os.makedirs(MUSIC_DIR, exist_ok=True)

# Directory to store final mixed audio per shot
AUDIO_DIR = os.path.join(DATA_DIR, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

# Directory for ambience and sound effect (SFX) files
SFX_DIR = os.path.join(DATA_DIR, "ambience_sfx")
os.makedirs(SFX_DIR, exist_ok=True)

# Directory for video clips if needed later
VIDEO_DIR = os.path.join(DATA_DIR, "video")
os.makedirs(VIDEO_DIR, exist_ok=True)

# Create folders if they don't exist
for path in [MUSIC_DIR, AUDIO_DIR, SFX_DIR]:
    os.makedirs(path, exist_ok=True)

# Context Data for AI Assistant
CONTEXT_DATA = os.path.join(BASE_DIR, "context_data")