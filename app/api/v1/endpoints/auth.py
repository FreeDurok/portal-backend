from datetime import timedelta
import time
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.security import verify_password, get_password_hash, create_access_token
from app.db.database import get_db
from app.db import models
from app.schemas.user import Token, UserCreate, User

router = APIRouter()


@router.post("/register", response_model=User)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    # Check if user already exists
    if db.query(models.User).filter(models.User.email == user_data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    if db.query(models.User).filter(models.User.username == user_data.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    # Create new user
    db_user = models.User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=get_password_hash(user_data.password),
        is_admin=False  # First user can be manually set as admin in DB
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login with username and password.
    Uses constant-time comparison and generic error messages to prevent:
    - Username enumeration
    - Timing attacks
    """
    start_time = time.time()
    
    user = db.query(models.User).filter(
        models.User.username == form_data.username
    ).first()
    
    # Always verify password even if user doesn't exist (prevents timing attack)
    is_valid = False
    if user:
        is_valid = verify_password(form_data.password, user.hashed_password)
    else:
        # Dummy hash verification to maintain constant timing
        # Using a valid bcrypt hash format to avoid crashes
        dummy_hash = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYk3fJK4Rqe"
        verify_password(form_data.password, dummy_hash)
    
    # Generic error message - doesn't reveal if username exists
    if not user or not is_valid:
        # Add small delay to make timing more consistent
        elapsed = time.time() - start_time
        if elapsed < 0.2:  # Minimum 200ms response time
            time.sleep(0.2 - elapsed)
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenziali non valide",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        elapsed = time.time() - start_time
        if elapsed < 0.2:
            time.sleep(0.2 - elapsed)
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenziali non valide",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "admin": user.is_admin},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


# OIDC endpoints can be extended here
@router.get("/oidc/login")
async def oidc_login():
    """Initiate OIDC login flow."""
    if not settings.OIDC_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="OIDC is not enabled"
        )
    # Implement OIDC flow with authlib
    return {"message": "OIDC login - to be implemented"}


@router.get("/oidc/callback")
async def oidc_callback():
    """Handle OIDC callback."""
    if not settings.OIDC_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="OIDC is not enabled"
        )
    # Implement OIDC callback with authlib
    return {"message": "OIDC callback - to be implemented"}
