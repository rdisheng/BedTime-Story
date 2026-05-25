from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, status
from jose import jwt
from backend.config import settings
from backend.schemas import PinVerifyRequest, TokenResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])

ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 24


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS)
    to_encode["exp"] = expire
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)


@router.post("/verify", response_model=TokenResponse)
async def verify_pin(request: PinVerifyRequest):
    if request.pin != settings.PIN_CODE:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="PIN 码错误",
        )
    token = create_access_token({"sub": "admin"})
    return TokenResponse(access_token=token)
