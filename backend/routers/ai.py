import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.models import AiStory, AiConversation
from backend.schemas import (
    AiChatRequest, AiStoryGenerateRequest,
    AiStoryCreate, AiStoryUpdate, AiStoryResponse,
    AiStoryListItem, AiConversationResponse, MarkRecordedRequest,
)
from backend.routers.deps import verify_pin
from backend.services import ai_service

router = APIRouter(prefix="/api/ai", tags=["ai"])


def _estimate_duration(word_count: int) -> int:
    return int(word_count / 150 * 60)


async def _get_history(db: AsyncSession, ai_story_id: int) -> list[dict]:
    q = (
        select(AiConversation)
        .where(AiConversation.ai_story_id == ai_story_id)
        .order_by(AiConversation.created_at)
    )
    rows = (await db.execute(q)).scalars().all()
    return [{"role": r.role, "content": r.content} for r in rows]


@router.post("/chat")
async def ai_chat(
    body: AiChatRequest,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    history = []
    ai_story_id = body.ai_story_id
    if ai_story_id:
        history = await _get_history(db, ai_story_id)

    collected = []

    async def generate():
        nonlocal ai_story_id
        try:
            async for delta in ai_service.stream_chat(body.message, history):
                collected.append(delta)
                data = json.dumps({"type": "content", "delta": delta}, ensure_ascii=False)
                yield f"data: {data}\n\n"

            full_content = "".join(collected)

            # Save conversation turns
            if ai_story_id is None:
                draft = AiStory(
                    title="未命名草稿",
                    content=full_content,
                    style=body.style,
                    length_type=body.length_type,
                    custom_params=body.custom_params.model_dump() if body.custom_params else None,
                    word_count=len(full_content),
                    estimated_duration=_estimate_duration(len(full_content)),
                )
                db.add(draft)
                await db.flush()
                ai_story_id = draft.id
                await db.refresh(draft)

            user_msg = AiConversation(ai_story_id=ai_story_id, role="user", content=body.message)
            ai_msg = AiConversation(ai_story_id=ai_story_id, role="assistant", content=full_content)
            db.add(user_msg)
            db.add(ai_msg)

            # Update story content
            story = await db.get(AiStory, ai_story_id)
            if story:
                story.content = full_content
                story.word_count = len(full_content)
                story.estimated_duration = _estimate_duration(len(full_content))

            await db.commit()

            done_data = json.dumps(
                {"type": "done", "ai_story_id": ai_story_id, "word_count": len(full_content)},
                ensure_ascii=False,
            )
            yield f"data: {done_data}\n\n"
        except Exception as e:
            err = json.dumps({"type": "error", "message": str(e)}, ensure_ascii=False)
            yield f"data: {err}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.post("/chat/story")
async def ai_generate_story(
    body: AiStoryGenerateRequest,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    collected = []
    created_id: list[int] = []

    async def generate():
        try:
            async for delta in ai_service.stream_generate_story(
                body.style,
                body.length_type,
                body.custom_params.model_dump() if body.custom_params else None,
                body.extra_message,
                [],
            ):
                collected.append(delta)
                data = json.dumps({"type": "content", "delta": delta}, ensure_ascii=False)
                yield f"data: {data}\n\n"

            full_content = "".join(collected)
            lines = full_content.strip().splitlines()
            title = "AI生成故事"
            if lines and lines[0].startswith("《") and lines[0].endswith("》"):
                title = lines[0][1:-1]

            draft = AiStory(
                title=title,
                content=full_content,
                style=body.style,
                length_type=body.length_type,
                custom_params=body.custom_params.model_dump() if body.custom_params else None,
                word_count=len(full_content),
                estimated_duration=_estimate_duration(len(full_content)),
            )
            db.add(draft)
            await db.flush()
            created_id.append(draft.id)

            user_prompt = f"生成{body.style}风格{body.length_type}故事"
            if body.extra_message:
                user_prompt += f"：{body.extra_message}"
            db.add(AiConversation(ai_story_id=draft.id, role="user", content=user_prompt))
            db.add(AiConversation(ai_story_id=draft.id, role="assistant", content=full_content))
            await db.commit()

            done_data = json.dumps(
                {"type": "done", "ai_story_id": draft.id, "word_count": len(full_content), "title": title},
                ensure_ascii=False,
            )
            yield f"data: {done_data}\n\n"
        except Exception as e:
            err = json.dumps({"type": "error", "message": str(e)}, ensure_ascii=False)
            yield f"data: {err}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.get("/stories", response_model=list[AiStoryListItem])
async def list_drafts(
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    q = select(AiStory).order_by(AiStory.created_at.desc())
    rows = (await db.execute(q)).scalars().all()
    return rows


@router.get("/stories/{ai_story_id}", response_model=AiStoryResponse)
async def get_draft(
    ai_story_id: int,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    story = await db.get(AiStory, ai_story_id)
    if not story:
        raise HTTPException(status_code=404, detail="草稿不存在")
    return story


@router.post("/stories", response_model=AiStoryResponse)
async def create_draft(
    body: AiStoryCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    word_count = len(body.content)
    story = AiStory(
        **body.model_dump(),
        word_count=word_count,
        estimated_duration=_estimate_duration(word_count),
    )
    db.add(story)
    await db.commit()
    await db.refresh(story)
    return story


@router.put("/stories/{ai_story_id}", response_model=AiStoryResponse)
async def update_draft(
    ai_story_id: int,
    body: AiStoryUpdate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    story = await db.get(AiStory, ai_story_id)
    if not story:
        raise HTTPException(status_code=404, detail="草稿不存在")
    data = body.model_dump(exclude_none=True)
    for k, v in data.items():
        setattr(story, k, v)
    if "content" in data:
        story.word_count = len(data["content"])
        story.estimated_duration = _estimate_duration(story.word_count)
    await db.commit()
    await db.refresh(story)
    return story


@router.delete("/stories/{ai_story_id}")
async def delete_draft(
    ai_story_id: int,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    story = await db.get(AiStory, ai_story_id)
    if not story:
        raise HTTPException(status_code=404, detail="草稿不存在")
    await db.delete(story)
    await db.commit()
    return {"success": True}


@router.post("/stories/{ai_story_id}/mark-recorded")
async def mark_recorded(
    ai_story_id: int,
    body: MarkRecordedRequest,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    story = await db.get(AiStory, ai_story_id)
    if not story:
        raise HTTPException(status_code=404, detail="草稿不存在")
    story.status = "recorded"
    story.linked_story_id = body.story_id
    await db.commit()
    return {"success": True}


@router.post("/stories/{ai_story_id}/regenerate")
async def regenerate(
    ai_story_id: int,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_pin),
):
    story = await db.get(AiStory, ai_story_id)
    if not story:
        raise HTTPException(status_code=404, detail="草稿不存在")

    params = story.custom_params
    collected = []

    async def generate():
        try:
            async for delta in ai_service.stream_generate_story(
                story.style, story.length_type, params, None, []
            ):
                collected.append(delta)
                data = json.dumps({"type": "content", "delta": delta}, ensure_ascii=False)
                yield f"data: {data}\n\n"

            full_content = "".join(collected)
            story.content = full_content
            story.word_count = len(full_content)
            story.estimated_duration = _estimate_duration(len(full_content))
            await db.commit()

            done_data = json.dumps(
                {"type": "done", "ai_story_id": ai_story_id, "word_count": len(full_content)},
                ensure_ascii=False,
            )
            yield f"data: {done_data}\n\n"
        except Exception as e:
            err = json.dumps({"type": "error", "message": str(e)}, ensure_ascii=False)
            yield f"data: {err}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
