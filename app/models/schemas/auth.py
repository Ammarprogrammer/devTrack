from pydantic import BaseModel, EmailStr, Field

class RegisterRequest(BaseModel):
    # What the user must send when registering
    name: str
    email: EmailStr   # EmailStr automatically validates it's a real email format
    password: str = Field(..., max_length=72)

class LoginRequest(BaseModel):
    # What the user must send when logging in
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    # What we send back after successful login
    access_token: str
    token_type: str = "bearer"