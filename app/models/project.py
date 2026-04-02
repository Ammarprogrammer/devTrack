# This defines the Project table in PostgreSQL. Every line is a column in the table.
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class Project(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None
    owner_id: int = Field(foreign_key="user.id")
    status: str = Field(default="active")  # "active" or "archived"
    created_at: datetime = Field(default_factory=datetime.utcnow)