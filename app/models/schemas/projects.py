from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# What user SENDS when creating a project
class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    # status is NOT here — new projects always start as "active"
    # owner_id is NOT here — we get it from the JWT token automatically



# What user SENDS when updating a project
class ProjectUpdate(BaseModel):
    # ALL fields are Optional here
    # because user might want to update only the name
    # or only the description — not everything at once
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None  # "active" or "archived"


# What we SEND BACK to the user
class ProjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    owner_id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True  # allows converting SQLModel object → this schema