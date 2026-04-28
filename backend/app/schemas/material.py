from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class MaterialCreate(BaseModel):
    title: str
    description: str = ""
    category: str = ""
    tag_ids: List[int] = []


class MaterialUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None


class TagOut(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class MaterialOut(BaseModel):
    id: int
    title: str
    description: str
    file_type: str
    file_size: int
    category: str
    uploaded_by: int
    is_public: bool
    preview_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    tags: List[TagOut] = []

    model_config = {"from_attributes": True}


class PaginatedMaterials(BaseModel):
    items: List[MaterialOut]
    total: int
    page: int
    size: int
    pages: int
