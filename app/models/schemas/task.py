from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# What user SENDS when creating a task
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Optional[str] = "medium"    # low / medium / high
    assignee_id: Optional[int] = None     # optional — task can be unassigned
    # status is NOT here — always starts as "todo"
    # project_id is NOT here — we get it from the URL


# What user SENDS when updating a task
class TaskUpdate(BaseModel):
    # ALL fields optional — user can update just one thing
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None        # low / medium / high
    status: Optional[str] = None          # todo / in_progress / done
    assignee_id: Optional[int] = None


# What we SEND BACK to the user
class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    project_id: int
    assignee_id: Optional[int] = None
    priority: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True