import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.config import settings
from backend.routers import auth, stories, comments, reactions, upload, ai

app = FastAPI(title="睡前故事电台 API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(stories.router)
app.include_router(comments.router)
app.include_router(reactions.router)
app.include_router(upload.router)
app.include_router(ai.router)

# Serve uploaded media files
media_dir = os.path.abspath(settings.MEDIA_DIR)
os.makedirs(media_dir, exist_ok=True)
app.mount("/media", StaticFiles(directory=media_dir), name="media")


@app.get("/health")
async def health():
    return {"status": "ok", "version": "2.0.0"}
