from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.config import settings

# This tells passlib to use bcrypt for hashing
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# -----------------------------------------------
# PASSWORD FUNCTIONS
# -----------------------------------------------

def hash_password(plain_password: str) -> str:
    return pwd_context.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# -----------------------------------------------
# JWT TOKEN FUNCTIONS
# -----------------------------------------------

def create_access_token(data: dict) -> str:
    # Make a copy of data so we don't modify the original
    to_encode = data.copy()

    # Set expiry time — current time + 30 minutes
    expire = datetime.utcnow() + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    # Add the expiry time into the token data
    to_encode.update({"exp": expire})

    # Create the JWT token using our secret key
    token = jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm
    )
    return token

def decode_access_token(token: str) -> dict:
    # Decode the token and return the data inside it
    # Raises JWTError if token is invalid or expired
    payload = jwt.decode(
        token,
        settings.secret_key,
        algorithms=[settings.algorithm]
    )
    return payload