from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.models import Comment, Story
from backend.schemas import CommentCreate, CommentResponse, UnreadCountResponse
from backend.routers.deps import verify_pin

router = APIRouter(prefix="/api", tags=["comments"])


@router.get("/stories/{story_id}/comments", response_model=list[CommentResponse])
async def list_comments(
    story_id: int,
    db: AsyncSession = Depends(get_db),
):
    story = await db.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="故事不存在")
    q = select(Comment).where(Comment.story_id == story_id).order_by(Comment.created_at.desc())
    rows = (await db.execute(q)).scalars().all()
    return rows


@router.post("/stories/{story_id}/comments", response_model=CommentResponse)
async def create_comment(
    story_id: int,
    body: CommentCreate,
    db: AsyncSession = Depends(get_db),
):
    story = await db.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="故事不存在")
    comment = Comment(story_id=story_id, **body.model_dump())
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return comment


@router.get("/comments/unread-count", response_model=UnreadCountResponse)
async def unread_count(
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    q = select(func.count()).where(Comment.is_read == False)
    count = (await db.execute(q)).scalar_one()
    return UnreadCountResponse(count=count)


@router.get("/comments", response_model=list[CommentResponse])
async def list_all_comments(
    story_id: int = Query(None),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    q = select(Comment)
    if story_id:
        q = q.where(Comment.story_id == story_id)
    q = q.order_by(Comment.created_at.desc())
    rows = (await db.execute(q)).scalars().all()
    return rows


@router.put("/comments/{comment_id}/read", response_model=CommentResponse)
async def mark_read(
    comment_id: int,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    comment = await db.get(Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="留言不存在")
    comment.is_read = True
    await db.commit()
    await db.refresh(comment)
    return comment
