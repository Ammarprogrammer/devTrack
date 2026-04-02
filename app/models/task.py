# This defines the Project table in PostgreSQL. Every line is a column in the table.
from sqlmodel import SQLModel, Field
from sqlalchemy import Column, Integer, ForeignKey
from typing import Optional
from datetime import datetime


class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None

    # ondelete="CASCADE" means:
    # when the project is deleted → automatically delete this task too
    project_id: Optional[int] = Field(
        default=None,
        sa_column=Column(Integer, ForeignKey("project.id", ondelete="CASCADE"))
    )

    assignee_id: Optional[int] = Field(
        default=None,
        foreign_key="user.id"
    )

    priority: str = Field(default="medium")   # low / medium / high
    status: str = Field(default="todo")        # todo / in_progress / done
    created_at: datetime = Field(default_factory=datetime.utcnow)