from fastapi import APIRouter, Depends, HTTPException, UploadFile, Form, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional
from datetime import datetime
from app.database import get_db
from app.models.user import User
from app.models.material import Material
from app.models.assignment import Assignment, Submission
from app.schemas.assignment import AssignmentCreate, AssignmentUpdate, AssignmentOut, SubmissionOut, GradeSubmission, PaginatedSubmissions
from app.services.file_service import save_file, delete_file, serve_file
from app.utils.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/assignments", tags=["Assignments"])


@router.post("", response_model=AssignmentOut)
async def create_assignment(
    body: AssignmentCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "teacher")),
):
    result = await db.execute(select(Material).where(Material.id == body.material_id))
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(status_code=400, detail="Material not found")
    assignment = Assignment(
        title=body.title,
        description=body.description,
        material_id=body.material_id,
        teacher_id=user.id,
        due_date=body.due_date,
        max_score=body.max_score,
    )
    db.add(assignment)
    await db.flush()
    await db.refresh(assignment)
    return AssignmentOut.model_validate(assignment)


@router.get("", response_model=dict)
async def list_assignments(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(Assignment)
    count_q = select(func.count(Assignment.id))

    if user.role == "student":
        pass
    elif user.role == "teacher":
        query = query.where(Assignment.teacher_id == user.id)
        count_q = count_q.where(Assignment.teacher_id == user.id)

    if status == "active":
        query = query.where(Assignment.is_active == True)
        count_q = count_q.where(Assignment.is_active == True)
    elif status == "expired":
        query = query.where(Assignment.due_date < datetime.now())
        count_q = count_q.where(Assignment.due_date < datetime.now())

    total = (await db.execute(count_q)).scalar() or 0
    offset = (page - 1) * size
    query = query.offset(offset).limit(size).order_by(Assignment.created_at.desc())
    result = await db.execute(query)
    assignments = result.scalars().all()

    items = []
    for a in assignments:
        data = AssignmentOut.model_validate(a).model_dump()
        sub_count = (await db.execute(select(func.count(Submission.id)).where(Submission.assignment_id == a.id))).scalar() or 0
        data["submission_count"] = sub_count
        items.append(data)

    return {
        "items": items,
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size if size else 0,
    }


@router.get("/{assignment_id}", response_model=dict)
async def get_assignment(assignment_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(select(Assignment).where(Assignment.id == assignment_id))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    data = AssignmentOut.model_validate(assignment).model_dump()
    sub_count = (await db.execute(select(func.count(Submission.id)).where(Submission.assignment_id == assignment_id))).scalar() or 0
    data["submission_count"] = sub_count

    result = await db.execute(select(Material).where(Material.id == assignment.material_id))
    material = result.scalar_one_or_none()
    data["material"] = {"id": material.id, "title": material.title, "file_type": material.file_type} if material else None
    return data


@router.put("/{assignment_id}", response_model=AssignmentOut)
async def update_assignment(
    assignment_id: int,
    body: AssignmentUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(Assignment).where(Assignment.id == assignment_id))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if user.role != "admin" and assignment.teacher_id != user.id:
        raise HTTPException(status_code=403, detail="Permission denied")

    if body.title is not None:
        assignment.title = body.title
    if body.description is not None:
        assignment.description = body.description
    if body.due_date is not None:
        assignment.due_date = body.due_date
    if body.max_score is not None:
        assignment.max_score = body.max_score
    if body.is_active is not None:
        assignment.is_active = body.is_active
    await db.flush()
    await db.refresh(assignment)
    return AssignmentOut.model_validate(assignment)


@router.delete("/{assignment_id}", status_code=204)
async def delete_assignment(
    assignment_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(Assignment).where(Assignment.id == assignment_id))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if user.role != "admin" and assignment.teacher_id != user.id:
        raise HTTPException(status_code=403, detail="Permission denied")
    await db.delete(assignment)
    await db.flush()


@router.post("/{assignment_id}/submissions", response_model=SubmissionOut)
async def submit_assignment(
    assignment_id: int,
    file: UploadFile = UploadFile(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(Assignment).where(Assignment.id == assignment_id))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    if user.role == "student":
        existing = await db.execute(select(Submission).where(Submission.assignment_id == assignment_id, Submission.student_id == user.id))
        sub = existing.scalar_one_or_none()
        if sub:
            delete_file(sub.file_path)
            sub.file_path, _ = await save_file(file, "submissions")
            sub.status = "submitted"
            await db.flush()
            return SubmissionOut.model_validate(sub)

        file_path, _ = await save_file(file, "submissions")
        sub = Submission(assignment_id=assignment_id, student_id=user.id, file_path=file_path, status="submitted")
        db.add(sub)
        await db.flush()
        await db.refresh(sub)
        return SubmissionOut.model_validate(sub)

    raise HTTPException(status_code=403, detail="Only students can submit")


@router.get("/{assignment_id}/submissions", response_model=PaginatedSubmissions)
async def list_submissions(
    assignment_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(Assignment).where(Assignment.id == assignment_id))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if user.role != "admin" and assignment.teacher_id != user.id:
        raise HTTPException(status_code=403, detail="Permission denied")

    count = (await db.execute(select(func.count(Submission.id)).where(Submission.assignment_id == assignment_id))).scalar() or 0
    offset = (page - 1) * size
    query = select(Submission).where(Submission.assignment_id == assignment_id).offset(offset).limit(size).order_by(Submission.submitted_at.desc())
    result = await db.execute(query)
    submissions = result.scalars().all()

    items = []
    for s in submissions:
        data = SubmissionOut.model_validate(s).model_dump()
        data["student_name"] = s.student.display_name or s.student.username
        items.append(data)

    return {"items": items, "total": count, "page": page, "size": size}


@router.get("/{assignment_id}/submissions/my", response_model=dict)
async def get_my_submission(assignment_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(
        select(Submission).where(Submission.assignment_id == assignment_id, Submission.student_id == user.id)
    )
    sub = result.scalar_one_or_none()
    if not sub:
        return {"submission": None}
    return {"submission": SubmissionOut.model_validate(sub)}


@router.put("/submissions/{submission_id}/grade", response_model=SubmissionOut)
async def grade_submission(
    submission_id: int,
    body: GradeSubmission,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "teacher")),
):
    result = await db.execute(select(Submission).where(Submission.id == submission_id))
    sub = result.scalar_one_or_none()
    if not sub:
        raise HTTPException(status_code=404, detail="Submission not found")
    result = await db.execute(select(Assignment).where(Assignment.id == sub.assignment_id))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if user.role != "admin" and assignment.teacher_id != user.id:
        raise HTTPException(status_code=403, detail="Permission denied")

    sub.score = body.score
    sub.feedback = body.feedback
    sub.status = "graded"
    await db.flush()
    await db.refresh(sub)
    return SubmissionOut.model_validate(sub)
