from pydantic import BaseModel, EmailStr

class UserResponse(BaseModel):
    # What we send back when someone asks for user info
    # Notice: NO password here — we never send passwords back!
    id: int
    name: str
    email: EmailStr
    role: str

    class Config:
        from_attributes = True  # Allows converting SQLModel objects to this schema