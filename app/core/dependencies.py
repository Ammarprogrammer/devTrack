from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session
from jose import JWTError
from app.database import get_session
from app.models.user import User
from app.core.security import decode_access_token

# This tells FastAPI "look for the token at /auth/login"
# When you click Authorize in Swagger UI, it uses this
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session)
) -> User:
    # If token is missing or wrong, we send this error
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token. Please login again.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # Step 1: Decode the token to get the data inside
        payload = decode_access_token(token)

        # Step 2: Get the user id from the token
        # "sub" is where we stored the user id
        user_id_str = payload.get("sub")

        # If there is no "sub" in the token, it's invalid
        if user_id_str is None:
            raise credentials_exception

        user_id = int(user_id_str)

    except JWTError:
        # Token is fake, expired, or tampered with
        raise credentials_exception

    # Step 3: Find the user in the database using the id
    user = session.get(User, user_id)

    # If user doesn't exist in DB (maybe deleted), reject
    if user is None:
        raise credentials_exception

    return user