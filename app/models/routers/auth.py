from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from app.database import get_session
from app.models.user import User
from app.models.schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from app.models.schemas.user import UserResponse
from app.core.security import hash_password, verify_password, create_access_token
from app.core.dependencies import get_current_user

# Create a router — think of it as a mini app just for auth routes
router = APIRouter(prefix="/auth", tags=["Authentication"])

# REGISTER ENDPOINT
@router.post("/register", response_model=UserResponse, status_code=201)
def register(request: RegisterRequest, session: Session = Depends(get_session)):

    #Check if email already exists in database
    existing_user = session.exec(
        select(User).where(User.email == request.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This email is already registered. Please login."
        )

    #Hash the password — NEVER store plain password
    hashed = hash_password(request.password)

    #Create a new User object
    new_user = User(
        name=request.name,
        email=request.email,
        hashed_password=hashed
    )

    #Save to database
    session.add(new_user)      # add to session (like a shopping cart)
    session.commit()           # actually save to PostgreSQL
    session.refresh(new_user)  # reload from DB to get the auto-generated id

    # Return the user (without password)
    return new_user



# LOGIN ENDPOINT
@router.post("/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):

    #Find user by email
    user = session.exec(
        select(User).where(User.email == form_data.username)
    ).first()

    #If user not found OR password is wrong → reject
    # We check both in one if statement for security
    # (don't tell hacker whether email or password was wrong)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    #Create JWT token with user id inside
    # We use str(user.id) because JWT "sub" should be a string
    token = create_access_token(data={"sub": str(user.id)})

    # Return the token
    return TokenResponse(access_token=token)


# GET CURRENT USER ENDPOINT
@router.get("/users/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    # get_current_user already did all the work
    # If we reach here, the user is logged in and valid
    # Just return their info
    return current_user