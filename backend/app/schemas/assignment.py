from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class AssignmentCreate(BaseModel):
    title: str
    description: str = ""
    material_id: int
    due_date: Optional[datetime] = None
    max_score: float = 100


class AssignmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    max_score: Optional[float] = None
    is_active: Optional[bool] = None


class AssignmentOut(BaseModel):
    id: int
    title: str
    description: str
    material_id: int
    teacher_id: int
    due_date: Optional[datetime] = None
    max_score: float
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SubmissionOut(BaseModel):
    id: int
    assignment_id: int
    student_id: int
    file_path: str
    score: Optional[float] = None
    feedback: str = ""
    status: str
    submitted_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class GradeSubmission(BaseModel):
    score: Optional[float] = None
    feedback: str = ""


class PaginatedSubmissions(BaseModel):
    items: List[SubmissionOut]
    total: int
    page: int
    size: int
