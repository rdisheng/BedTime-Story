from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field


# ─── Auth ────────────────────────────────────────────────────────────────────

class PinVerifyRequest(BaseModel):
    pin: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ─── Reaction ────────────────────────────────────────────────────────────────

class ReactionCreate(BaseModel):
    emoji: str

class ReactionResponse(BaseModel):
    id: int
    story_id: int
    emoji: str
    created_at: datetime

    class Config:
        from_attributes = True

class ReactionStats(BaseModel):
    emoji: str
    count: int


# ─── Comment ─────────────────────────────────────────────────────────────────

class CommentCreate(BaseModel):
    nickname: str = "小可爱"
    content: str = Field(..., max_length=500)

class CommentResponse(BaseModel):
    id: int
    story_id: int
    nickname: str
    content: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True

class UnreadCountResponse(BaseModel):
    count: int


# ─── Story ───────────────────────────────────────────────────────────────────

class StoryCreate(BaseModel):
    title: str = Field(..., max_length=100)
    description: Optional[str] = None
    audio_url: str
    cover_url: Optional[str] = None
    series: str = "默认"
    duration: Optional[int] = None
    ai_story_id: Optional[int] = None

class StoryUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    cover_url: Optional[str] = None
    series: Optional[str] = None

class StoryResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    audio_url: str
    cover_url: Optional[str]
    series: str
    duration: Optional[int]
    play_count: int
    ai_story_id: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class StoryListResponse(BaseModel):
    success: bool = True
    data: list[StoryResponse]
    total: int
    page: int
    page_size: int

class CalendarResponse(BaseModel):
    year: int
    month: int
    dates: list[str]


# ─── Upload ───────────────────────────────────────────────────────────────────

class UploadResponse(BaseModel):
    url: str
    filename: str
    size: int
    duration: Optional[int] = None


# ─── AI Story ────────────────────────────────────────────────────────────────

class AiCustomParams(BaseModel):
    character_a: Optional[str] = None
    character_b: Optional[str] = None
    location: Optional[str] = None
    theme_keywords: Optional[list[str]] = None

class AiChatRequest(BaseModel):
    ai_story_id: Optional[int] = None
    message: str
    style: str = "浪漫"
    length_type: str = "中篇"
    custom_params: Optional[AiCustomParams] = None

class AiStoryGenerateRequest(BaseModel):
    style: str = "浪漫"
    length_type: str = "中篇"
    custom_params: Optional[AiCustomParams] = None
    extra_message: Optional[str] = None

class AiStoryCreate(BaseModel):
    title: str = Field(..., max_length=100)
    content: str
    style: str = "浪漫"
    length_type: str = "中篇"
    custom_params: Optional[dict] = None

class AiStoryUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=100)
    content: Optional[str] = None

class AiStoryResponse(BaseModel):
    id: int
    title: str
    content: str
    style: str
    length_type: str
    custom_params: Optional[Any]
    ai_provider: str
    status: str
    linked_story_id: Optional[int]
    word_count: int
    estimated_duration: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AiStoryListItem(BaseModel):
    id: int
    title: str
    style: str
    length_type: str
    word_count: int
    estimated_duration: int
    status: str
    ai_provider: str
    created_at: datetime

    class Config:
        from_attributes = True

class AiConversationResponse(BaseModel):
    id: int
    ai_story_id: Optional[int]
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True

class MarkRecordedRequest(BaseModel):
    story_id: int
