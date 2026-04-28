import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.models.prompt import Prompt
from app.schemas.prompt import PromptCreate, PromptUpdate, PromptOut, PaginatedPrompts
from app.utils.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/prompts", tags=["Prompts"])


@router.post("", response_model=PromptOut)
async def create_prompt(
    body: PromptCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    prompt = Prompt(
        title=body.title,
        content=body.content,
        category=body.category,
        tags_json=json.dumps(body.tags),
        created_by=user.id,
        is_public=body.is_public,
    )
    db.add(prompt)
    await db.flush()
    await db.refresh(prompt)
    return _prompt_to_out(prompt)


@router.get("", response_model=PaginatedPrompts)
async def list_prompts(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(Prompt)
    count_q = select(func.count(Prompt.id))
    conditions = [Prompt.is_public == True]

    if category:
        conditions.append(Prompt.category == category)
    if search:
        conditions.append(Prompt.title.ilike(f"%{search}%"))

    for c in conditions:
        query = query.where(c)
        count_q = count_q.where(c)

    total = (await db.execute(count_q)).scalar() or 0
    offset = (page - 1) * size
    query = query.options().offset(offset).limit(size).order_by(Prompt.created_at.desc())
    result = await db.execute(query)
    prompts = result.scalars().all()

    return {
        "items": [_prompt_to_out(p) for p in prompts],
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size if size else 0,
    }


@router.get("/{prompt_id}", response_model=PromptOut)
async def get_prompt(prompt_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(select(Prompt).where(Prompt.id == prompt_id))
    prompt = result.scalar_one_or_none()
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    if not prompt.is_public and prompt.created_by != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Permission denied")
    return _prompt_to_out(prompt)


@router.put("/{prompt_id}", response_model=PromptOut)
async def update_prompt(
    prompt_id: int,
    body: PromptUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(Prompt).where(Prompt.id == prompt_id))
    prompt = result.scalar_one_or_none()
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    if prompt.created_by != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Permission denied")

    if body.title is not None:
        prompt.title = body.title
    if body.content is not None:
        prompt.content = body.content
    if body.category is not None:
        prompt.category = body.category
    if body.tags is not None:
        prompt.tags_json = json.dumps(body.tags)
    if body.is_public is not None:
        prompt.is_public = body.is_public
    await db.flush()
    await db.refresh(prompt)
    return _prompt_to_out(prompt)


@router.delete("/{prompt_id}", status_code=204)
async def delete_prompt(
    prompt_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(Prompt).where(Prompt.id == prompt_id))
    prompt = result.scalar_one_or_none()
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    if prompt.created_by != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Permission denied")
    await db.delete(prompt)
    await db.flush()


@router.post("/{prompt_id}/copy", response_model=dict)
async def copy_prompt(prompt_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(select(Prompt).where(Prompt.id == prompt_id))
    prompt = result.scalar_one_or_none()
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    prompt.usage_count += 1
    await db.flush()
    return {"success": True, "usage_count": prompt.usage_count}


def _prompt_to_out(p) -> dict:
    try:
        tags = json.loads(p.tags_json) if p.tags_json else []
    except json.JSONDecodeError:
        tags = []
    return {
        "id": p.id,
        "title": p.title,
        "content": p.content,
        "category": p.category,
        "tags": tags,
        "created_by": p.created_by,
        "is_public": p.is_public,
        "usage_count": p.usage_count,
        "created_at": p.created_at,
        "updated_at": p.updated_at,
    }
