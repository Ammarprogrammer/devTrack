# This defines the Comment table in PostgreSQL. Every line is a column in the table.
from sqlmodel import SQLModel, Field
from sqlalchemy import Column, Integer, ForeignKey
from typing import Optional
from datetime import datetime


class Comment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    # when task deleted → delete comments too
    task_id: int = Field(
        sa_column=Column(Integer, ForeignKey("task.id", ondelete="CASCADE"))
    )

    author_id: int = Field(foreign_key="user.id")
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)