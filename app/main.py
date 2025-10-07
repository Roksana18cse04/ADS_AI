from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.image_generator import router as image_router
from app.routes.video_generator import router as video_router
from app.routes.vedio_ads import router as video_ads_router
from app.routes.image_ads import router as image_ads_router
from app.routes.ads_generator import router as ads_router
from app.routes.bot import router as bot_router
import os
from app.logger_config import setup_logging
setup_logging()


app = FastAPI(title="Ads AI Generator")

origins = [
    "http://localhost:5173",  # frontend
    "http://127.0.0.1:5173",
    "https://adelo.ai",
    "https://taupe-brigadeiros-191de8.netlify.app"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(image_router, prefix="/library", tags=['Library Content'] )
app.include_router(video_router, prefix="/library", tags=['Library Content'] )
app.include_router(ads_router, prefix="/ads", tags=["Ads"])
app.include_router(video_ads_router, prefix="/ads", tags=["Video Ads"])
app.include_router(image_ads_router)
app.include_router(bot_router, prefix="/chatting", tags=['Chat'])


@app.get("/")
def read_root():
    return {"message": "Welcome to the Ads AI Generator API"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
