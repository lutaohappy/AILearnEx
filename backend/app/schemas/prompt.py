from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class PromptCreate(BaseModel):
    title: str
    content: str
    category: str = ""
    tags: List[str] = []
    is_public: bool = True


class PromptUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    is_public: Optional[bool] = None


class PromptOut(BaseModel):
    id: int
    title: str
    content: str
    category: str
    tags: List[str] = []
    created_by: int
    is_public: bool
    usage_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PaginatedPrompts(BaseModel):
    items: List[PromptOut]
    total: int
    page: int
    size: int
    pages: int
