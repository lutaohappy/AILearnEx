from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class TagCreate(BaseModel):
    name: str
    description: str = ""
    parent_id: Optional[int] = None


class TagUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    parent_id: Optional[int] = None


class TagOut(BaseModel):
    id: int
    name: str
    description: str
    parent_id: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TagTreeOut(BaseModel):
    id: int
    name: str
    description: str
    children: List["TagTreeOut"] = []

    model_config = {"from_attributes": True}


class MaterialTagsUpdate(BaseModel):
    tag_ids: List[int]
