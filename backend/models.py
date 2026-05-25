from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Integer, String, Text, Boolean, DateTime, JSON,
    ForeignKey, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.database import Base


class Story(Base):
    __tablename__ = "stories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    audio_url: Mapped[str] = mapped_column(String(255), nullable=False)
    cover_url: Mapped[Optional[str]] = mapped_column(String(255))
    series: Mapped[str] = mapped_column(String(50), default="默认")
    duration: Mapped[Optional[int]] = mapped_column(Integer)
    play_count: Mapped[int] = mapped_column(Integer, default=0)
    ai_story_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("ai_stories.id", use_alter=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    reactions: Mapped[list["Reaction"]] = relationship("Reaction", back_populates="story", cascade="all, delete-orphan")
    comments: Mapped[list["Comment"]] = relationship("Comment", back_populates="story", cascade="all, delete-orphan")
    ai_story: Mapped[Optional["AiStory"]] = relationship("AiStory", foreign_keys=[ai_story_id], back_populates="linked_stories")


class Reaction(Base):
    __tablename__ = "reactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    story_id: Mapped[int] = mapped_column(Integer, ForeignKey("stories.id", ondelete="CASCADE"), nullable=False)
    emoji: Mapped[str] = mapped_column(String(10), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    story: Mapped["Story"] = relationship("Story", back_populates="reactions")


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    story_id: Mapped[int] = mapped_column(Integer, ForeignKey("stories.id", ondelete="CASCADE"), nullable=False)
    nickname: Mapped[str] = mapped_column(String(30), default="小可爱")
    content: Mapped[str] = mapped_column(String(500), nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    story: Mapped["Story"] = relationship("Story", back_populates="comments")


class AiStory(Base):
    __tablename__ = "ai_stories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    style: Mapped[str] = mapped_column(String(50), default="浪漫")
    length_type: Mapped[str] = mapped_column(String(20), default="中篇")
    custom_params: Mapped[Optional[dict]] = mapped_column(JSON)
    ai_provider: Mapped[str] = mapped_column(String(30), default="deepseek")
    status: Mapped[str] = mapped_column(String(20), default="draft")
    linked_story_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("stories.id", ondelete="SET NULL"), nullable=True)
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    estimated_duration: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    conversations: Mapped[list["AiConversation"]] = relationship("AiConversation", back_populates="ai_story", cascade="all, delete-orphan")
    linked_stories: Mapped[list["Story"]] = relationship("Story", foreign_keys="Story.ai_story_id", back_populates="ai_story")


class AiConversation(Base):
    __tablename__ = "ai_conversations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ai_story_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("ai_stories.id", ondelete="CASCADE"), nullable=True)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    ai_story: Mapped[Optional["AiStory"]] = relationship("AiStory", back_populates="conversations")
