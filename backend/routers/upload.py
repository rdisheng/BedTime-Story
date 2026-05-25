import os
import uuid
import aiofiles
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from backend.config import settings
from backend.schemas import UploadResponse
from backend.routers.deps import verify_pin
from backend.utils.audio import get_audio_duration

router = APIRouter(prefix="/api/upload", tags=["upload"])

ALLOWED_AUDIO = {"mp3", "m4a", "wav", "ogg", "aac"}
ALLOWED_IMAGE = {"jpg", "jpeg", "png", "webp"}


def _ext(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def _media_path() -> str:
    path = os.path.abspath(settings.MEDIA_DIR)
    os.makedirs(path, exist_ok=True)
    return path


@router.post("/audio", response_model=UploadResponse)
async def upload_audio(
    file: UploadFile = File(...),
    _: str = Depends(verify_pin),
):
    ext = _ext(file.filename or "")
    if ext not in ALLOWED_AUDIO:
        raise HTTPException(status_code=400, detail=f"不支持的音频格式: {ext}")

    max_bytes = settings.MAX_AUDIO_SIZE_MB * 1024 * 1024
    content = await file.read()
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"文件过大，最大 {settings.MAX_AUDIO_SIZE_MB}MB")

    filename = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(_media_path(), filename)
    async with aiofiles.open(save_path, "wb") as f:
        await f.write(content)

    duration = get_audio_duration(save_path)
    url = f"/media/{filename}"
    return UploadResponse(url=url, filename=filename, size=len(content), duration=duration)


@router.post("/cover", response_model=UploadResponse)
async def upload_cover(
    file: UploadFile = File(...),
    _: str = Depends(verify_pin),
):
    ext = _ext(file.filename or "")
    if ext not in ALLOWED_IMAGE:
        raise HTTPException(status_code=400, detail=f"不支持的图片格式: {ext}")

    max_bytes = settings.MAX_IMAGE_SIZE_MB * 1024 * 1024
    content = await file.read()
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"文件过大，最大 {settings.MAX_IMAGE_SIZE_MB}MB")

    filename = f"cover_{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(_media_path(), filename)
    async with aiofiles.open(save_path, "wb") as f:
        await f.write(content)

    url = f"/media/{filename}"
    return UploadResponse(url=url, filename=filename, size=len(content))
