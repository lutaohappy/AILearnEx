from typing import Optional
from sqlalchemy import String, Integer, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.database import Base


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    description: Mapped[str] = mapped_column(String(500), default="")
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("tags.id"), nullable=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(default=func.now())

    creator = relationship("User", back_populates="created_tags")
    parent = relationship("Tag", remote_side=[id], lazy="selectin")
    children = relationship("Tag", back_populates="parent", lazy="selectin")
    material_tags = relationship("MaterialTag", back_populates="tag", cascade="all, delete-orphan")
