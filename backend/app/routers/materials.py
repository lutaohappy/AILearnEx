from fastapi import APIRouter, Depends, HTTPException, UploadFile, Form, Query, Request
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional, List
import os
from app.database import get_db
from app.models.user import User
from app.models.material import Material, MaterialTag
from app.models.tag import Tag
from app.schemas.material import MaterialOut, PaginatedMaterials
from app.services.file_service import save_file, delete_file, serve_file, stream_video, get_file_type
from app.services.preview_service import convert_to_pdf_async
from app.utils.dependencies import get_current_user, get_current_user_query, require_role

router = APIRouter(prefix="/api/materials", tags=["Materials"])

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _resolve_path(path: str) -> str:
    """Convert relative path to absolute path based on backend directory."""
    if not path:
        return path
    clean = path.lstrip("./")
    if os.path.isabs(clean):
        return clean
    return os.path.join(BACKEND_DIR, clean)


@router.post("", response_model=MaterialOut)
async def upload_material(
    title: str = Form(...),
    description: str = Form(""),
    category: str = Form(""),
    tag_ids: str = Form("[]"),
    file: UploadFile = UploadFile(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "teacher")),
):
    import json
    try:
        parsed_tag_ids = json.loads(tag_ids) if tag_ids else []
    except json.JSONDecodeError:
        parsed_tag_ids = []

    file_path, file_size = await save_file(file, "materials")
    file_type = get_file_type(file.filename)

    material = Material(
        title=title,
        description=description,
        category=category,
        file_path=file_path,
        file_type=file_type,
        file_size=file_size,
        uploaded_by=user.id,
    )
    db.add(material)
    await db.flush()

    for tid in parsed_tag_ids:
        result = await db.execute(select(Tag).where(Tag.id == tid))
        tag = result.scalar_one_or_none()
        if tag:
            db.add(MaterialTag(material_id=material.id, tag_id=tid))

    await db.flush()
    await db.refresh(material)

    # Async convert PPT/Word to PDF for preview
    if file_type in ("ppt", "word"):
        import asyncio
        loop = asyncio.get_event_loop()
        loop.create_task(_convert_and_save(material.id, file_path, db))

    # Reload with tags
    result = await db.execute(
        select(Material).options(selectinload(Material.tags).selectinload(MaterialTag.tag)).where(Material.id == material.id)
    )
    material = result.scalar_one()
    return _material_to_out(material)


async def _convert_and_save(material_id: int, file_path: str, db: AsyncSession):
    from app.models.material import Material
    preview = await convert_to_pdf_async(file_path)
    if preview:
        result = await db.execute(select(Material).where(Material.id == material_id))
        mat = result.scalar_one_or_none()
        if mat:
            mat.preview_path = preview
            await db.flush()


@router.get("", response_model=PaginatedMaterials)
async def list_materials(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    file_type: Optional[str] = None,
    category: Optional[str] = None,
    search: Optional[str] = None,
    tag_id: Optional[int] = None,
    sort: str = Query("created_at"),
    order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(Material).options(selectinload(Material.tags).selectinload(MaterialTag.tag))
    count_query = select(func.count(Material.id))

    # Owner-only: only show own materials (admins see all)
    if user.role != "admin":
        conditions = [Material.uploaded_by == user.id]
    else:
        conditions = []

    if file_type:
        conditions.append(Material.file_type == file_type)
    if category:
        conditions.append(Material.category == category)
    if search:
        conditions.append(Material.title.ilike(f"%{search}%"))
    if tag_id:
        query = query.join(MaterialTag).where(MaterialTag.tag_id == tag_id)
        count_query = count_query.join(MaterialTag).where(MaterialTag.tag_id == tag_id)

    for c in conditions:
        query = query.where(c)
        count_query = count_query.where(c)

    total = (await db.execute(count_query)).scalar() or 0
    sort_col = getattr(Material, sort, Material.created_at)
    if order == "asc":
        query = query.order_by(sort_col.asc())
    else:
        query = query.order_by(sort_col.desc())

    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    materials = result.scalars().all()

    return {
        "items": [_material_to_out(m) for m in materials],
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size if size else 0,
    }


@router.get("/{material_id}", response_model=MaterialOut)
async def get_material(material_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(
        select(Material).options(selectinload(Material.tags).selectinload(MaterialTag.tag)).where(Material.id == material_id)
    )
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    if material.uploaded_by != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Permission denied")
    return _material_to_out(material)


@router.put("/{material_id}", response_model=MaterialOut)
async def update_material(
    material_id: int,
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    tag_ids: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    import json
    result = await db.execute(select(Material).where(Material.id == material_id))
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    if material.uploaded_by != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Permission denied")

    if title is not None:
        material.title = title
    if description is not None:
        material.description = description
    if category is not None:
        material.category = category
    if tag_ids is not None:
        try:
            parsed = json.loads(tag_ids)
            await db.execute(MaterialTag.__table__.delete().where(MaterialTag.material_id == material_id))
            for tid in parsed:
                db.add(MaterialTag(material_id=material_id, tag_id=tid))
        except json.JSONDecodeError:
            pass

    await db.flush()
    await db.refresh(material)

    result = await db.execute(
        select(Material).options(selectinload(Material.tags).selectinload(MaterialTag.tag)).where(Material.id == material_id)
    )
    return _material_to_out(result.scalar_one())


@router.delete("/{material_id}", status_code=204)
async def delete_material(material_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(select(Material).where(Material.id == material_id))
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    if material.uploaded_by != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Permission denied")
    delete_file(_resolve_path(material.file_path))
    if material.preview_path:
        delete_file(_resolve_path(material.preview_path))
    await db.delete(material)
    await db.flush()


@router.get("/{material_id}/download")
async def download_material(material_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user_query)):
    result = await db.execute(select(Material).where(Material.id == material_id))
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    if material.uploaded_by != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Permission denied")
    return serve_file(_resolve_path(material.file_path))


@router.get("/{material_id}/stream")
async def stream_material(material_id: int, request: Request, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user_query)):
    result = await db.execute(select(Material).where(Material.id == material_id))
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    if material.uploaded_by != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Permission denied")
    if material.file_type != "video":
        raise HTTPException(status_code=400, detail="Only video files can be streamed")
    return await stream_video(request, _resolve_path(material.file_path))


@router.get("/{material_id}/preview")
async def preview_material(material_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user_query)):
    from fastapi.responses import FileResponse
    result = await db.execute(select(Material).where(Material.id == material_id))
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    if material.uploaded_by != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Permission denied")

    # If it's already a PDF, serve it directly
    if material.file_type == "pdf":
        return FileResponse(_resolve_path(material.file_path), media_type="application/pdf", headers={"Content-Disposition": "inline"})

    # For images, serve directly
    if material.file_type == "image":
        mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".gif": "image/gif"}
        mime = mime_map.get(os.path.splitext(material.file_path)[1].lower(), "image/jpeg")
        return FileResponse(_resolve_path(material.file_path), media_type=mime, headers={"Content-Disposition": "inline"})

    # For PPT/Word, use the preview PDF
    resolved_preview = _resolve_path(material.preview_path) if material.preview_path else None
    if resolved_preview and os.path.exists(resolved_preview):
        return FileResponse(resolved_preview, media_type="application/pdf", headers={"Content-Disposition": "inline"})

    # Trigger conversion if not yet done
    if material.file_type in ("ppt", "word"):
        preview = await convert_to_pdf_async(_resolve_path(material.file_path))
        if preview:
            material.preview_path = preview
            await db.flush()
            return FileResponse(preview, media_type="application/pdf", headers={"Content-Disposition": "inline"})

    raise HTTPException(status_code=404, detail="Preview not available")


def _material_to_out(m) -> dict:
    from app.schemas.material import TagOut
    tags = [TagOut.model_validate(mt.tag) for mt in m.tags]
    return {
        "id": m.id,
        "title": m.title,
        "description": m.description,
        "file_type": m.file_type,
        "file_size": m.file_size,
        "category": m.category,
        "uploaded_by": m.uploaded_by,
        "is_public": m.is_public,
        "preview_path": m.preview_path,
        "created_at": m.created_at,
        "updated_at": m.updated_at,
        "tags": tags,
    }
