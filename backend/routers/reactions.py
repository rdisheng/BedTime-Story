from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.models import Reaction, Story
from backend.schemas import ReactionCreate, ReactionStats

router = APIRouter(prefix="/api/stories", tags=["reactions"])


@router.get("/{story_id}/reactions", response_model=list[ReactionStats])
async def get_reactions(story_id: int, db: AsyncSession = Depends(get_db)):
    story = await db.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="故事不存在")
    q = (
        select(Reaction.emoji, func.count(Reaction.id).label("count"))
        .where(Reaction.story_id == story_id)
        .group_by(Reaction.emoji)
    )
    rows = (await db.execute(q)).all()
    return [ReactionStats(emoji=r.emoji, count=r.count) for r in rows]


@router.post("/{story_id}/reactions")
async def add_reaction(
    story_id: int,
    body: ReactionCreate,
    db: AsyncSession = Depends(get_db),
):
    story = await db.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="故事不存在")
    reaction = Reaction(story_id=story_id, emoji=body.emoji)
    db.add(reaction)
    await db.commit()
    return {"success": True}
