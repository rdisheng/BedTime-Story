from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, extract
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.models import Story
from backend.schemas import (
    StoryCreate, StoryUpdate, StoryResponse,
    StoryListResponse, CalendarResponse
)
from backend.routers.deps import verify_pin

router = APIRouter(prefix="/api/stories", tags=["stories"])


@router.get("", response_model=StoryListResponse)
async def list_stories(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    series: str = Query(None),
    search: str = Query(None),
    db: AsyncSession = Depends(get_db),
):
    q = select(Story)
    if series:
        q = q.where(Story.series == series)
    if search:
        q = q.where(Story.title.contains(search))
    total_q = select(func.count()).select_from(q.subquery())
    total = (await db.execute(total_q)).scalar_one()
    q = q.order_by(Story.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    rows = (await db.execute(q)).scalars().all()
    return StoryListResponse(data=rows, total=total, page=page, page_size=page_size)


@router.get("/calendar/{year}/{month}", response_model=CalendarResponse)
async def get_calendar(year: int, month: int, db: AsyncSession = Depends(get_db)):
    q = select(Story.created_at).where(
        extract("year", Story.created_at) == year,
        extract("month", Story.created_at) == month,
    )
    rows = (await db.execute(q)).scalars().all()
    dates = sorted({dt.strftime("%Y-%m-%d") for dt in rows})
    return CalendarResponse(year=year, month=month, dates=dates)


@router.get("/{story_id}", response_model=StoryResponse)
async def get_story(story_id: int, db: AsyncSession = Depends(get_db)):
    story = await db.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="故事不存在")
    return story


@router.post("", response_model=StoryResponse)
async def create_story(
    body: StoryCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    story = Story(**body.model_dump())
    db.add(story)
    await db.commit()
    await db.refresh(story)
    return story


@router.put("/{story_id}", response_model=StoryResponse)
async def update_story(
    story_id: int,
    body: StoryUpdate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    story = await db.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="故事不存在")
    for k, v in body.model_dump(exclude_none=True).items():
        setattr(story, k, v)
    await db.commit()
    await db.refresh(story)
    return story


@router.delete("/{story_id}")
async def delete_story(
    story_id: int,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    story = await db.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="故事不存在")
    await db.delete(story)
    await db.commit()
    return {"success": True}


@router.post("/{story_id}/play")
async def increment_play(story_id: int, db: AsyncSession = Depends(get_db)):
    story = await db.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="故事不存在")
    story.play_count += 1
    await db.commit()
    return {"play_count": story.play_count}
