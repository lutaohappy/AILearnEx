from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from app.database import get_db
from app.models.user import User
from app.models.tag import Tag
from app.models.material import MaterialTag
from app.schemas.tag import TagCreate, TagUpdate, TagOut, TagTreeOut, MaterialTagsUpdate
from app.utils.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/tags", tags=["Tags"])


@router.post("", response_model=TagOut)
async def create_tag(
    body: TagCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "teacher")),
):
    existing = await db.execute(select(Tag).where(Tag.name == body.name))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Tag name already exists")
    tag = Tag(name=body.name, description=body.description, parent_id=body.parent_id, created_by=user.id)
    db.add(tag)
    await db.flush()
    await db.refresh(tag)
    return TagOut.model_validate(tag)


@router.get("", response_model=List[TagOut])
async def list_tags(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(select(Tag).order_by(Tag.name))
    tags = result.scalars().all()
    return [TagOut.model_validate(t) for t in tags]


@router.get("/tree", response_model=list[TagTreeOut])
async def get_tag_tree(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(select(Tag).order_by(Tag.name))
    tags = result.scalars().all()
    tag_map = {}
    for t in tags:
        tag_map[t.id] = {"id": t.id, "name": t.name, "description": t.description, "parent_id": t.parent_id, "children": []}
    tree = []
    for t in tags:
        if t.parent_id and t.parent_id in tag_map:
            tag_map[t.parent_id]["children"].append(tag_map[t.id])
        elif not t.parent_id:
            tree.append(tag_map[t.id])
    def to_tree_out(item):
        return TagTreeOut(
            id=item["id"],
            name=item["name"],
            description=item["description"],
            children=[to_tree_out(c) for c in item["children"]],
        )
    return [to_tree_out(t) for t in tree]


@router.get("/{tag_id}", response_model=dict)
async def get_tag_detail(tag_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(select(Tag).where(Tag.id == tag_id))
    tag = result.scalar_one_or_none()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    count = (await db.execute(select(func.count(MaterialTag.id)).where(MaterialTag.tag_id == tag_id))).scalar() or 0
    return {**TagOut.model_validate(tag).model_dump(), "material_count": count}


@router.put("/{tag_id}", response_model=TagOut)
async def update_tag(
    tag_id: int,
    body: TagUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "teacher")),
):
    result = await db.execute(select(Tag).where(Tag.id == tag_id))
    tag = result.scalar_one_or_none()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    if body.name is not None:
        existing = await db.execute(select(Tag).where(Tag.name == body.name, Tag.id != tag_id))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Tag name already exists")
        tag.name = body.name
    if body.description is not None:
        tag.description = body.description
    if body.parent_id is not None:
        if body.parent_id == tag_id:
            raise HTTPException(status_code=400, detail="Cannot set self as parent")
        tag.parent_id = body.parent_id
    await db.flush()
    await db.refresh(tag)
    return TagOut.model_validate(tag)


@router.delete("/{tag_id}", status_code=204)
async def delete_tag(tag_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(require_role("admin", "teacher"))):
    result = await db.execute(select(Tag).where(Tag.id == tag_id))
    tag = result.scalar_one_or_none()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    await db.delete(tag)
    await db.flush()


@router.post("/material/{material_id}/tags", status_code=201)
async def assign_tags(material_id: int, body: MaterialTagsUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(require_role("admin", "teacher"))):
    from app.models.material import Material
    result = await db.execute(select(Material).where(Material.id == material_id))
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    for tid in body.tag_ids:
        existing = await db.execute(select(MaterialTag).where(MaterialTag.material_id == material_id, MaterialTag.tag_id == tid))
        if not existing.scalar_one_or_none():
            db.add(MaterialTag(material_id=material_id, tag_id=tid))
    await db.flush()


@router.delete("/material/{material_id}/tags/{tag_id}", status_code=204)
async def remove_tag(material_id: int, tag_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(require_role("admin", "teacher"))):
    result = await db.execute(select(MaterialTag).where(MaterialTag.material_id == material_id, MaterialTag.tag_id == tag_id))
    mt = result.scalar_one_or_none()
    if mt:
        await db.delete(mt)
        await db.flush()
