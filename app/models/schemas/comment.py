from pydantic import BaseModel
from datetime import datetime


# What user SENDS when adding a comment
class CommentCreate(BaseModel):
    content: str    # just the text of the comment
    # task_id is NOT here — we get it from the URL
    # author_id is NOT here — we get it from JWT token


# What we SEND BACK to the user
class CommentResponse(BaseModel):
    id: int
    task_id: int
    author_id: int
    content: str
    created_at: datetime

    class Config:
        from_attributes = True