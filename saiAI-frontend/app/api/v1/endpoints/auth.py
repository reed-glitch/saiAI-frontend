from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.security import create_access_token
from app.core.dependencies import get_current_user, get_user_by_email, create_demo_user, DEMO_USERS
from datetime import timedelta
from typing import Optional

router = APIRouter()

@router.post("/register")
async def register(email: str, username: str, password: str, name: str):
    """Register a new user."""
    # Check if user already exists
    if get_user_by_email(email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create demo user
    user = create_demo_user(email, username, password, name)
    
    # Create token
    access_token_expires = timedelta(minutes=60 * 24)  # 24 hours
    access_token = create_access_token(
        data={"sub": user["email"]}, 
        expires_delta=access_token_expires
    )
    
    return {
        "id": user["id"],
        "email": user["email"],
        "username": user["username"],
        "name": user["name"],
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.post("/login")
async def login(email: str, password: str):
    """Authenticate user and return JWT token."""
    # Check demo users
    user = get_user_by_email(email)
    
    if not user or user["password"] != password:
        # For demo, also try username as email
        for demo_user in DEMO_USERS.values():
            if demo_user["username"] == email and demo_user["password"] == password:
                user = demo_user
                break
    
    if not user:
        # Auto-create demo user for testing
        user = {
            "id": len(DEMO_USERS) + 1,
            "email": email,
            "username": email.split("@")[0],
            "password": password,
            "name": email.split("@")[0].title()
        }
    
    # Create token
    access_token_expires = timedelta(minutes=60 * 24)  # 24 hours
    access_token = create_access_token(
        data={"sub": user["email"]}, 
        expires_delta=access_token_expires
    )
    
    return {
        "id": user["id"],
        "email": user["email"],
        "username": user["username"],
        "name": user.get("name", user["username"]),
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.post("/demo-login")
async def demo_login():
    """Login with demo account."""
    user = DEMO_USERS["demo@saiAI.app"]
    
    access_token_expires = timedelta(minutes=60 * 24)
    access_token = create_access_token(
        data={"sub": user["email"]}, 
        expires_delta=access_token_expires
    )
    
    return {
        "id": user["id"],
        "email": user["email"],
        "username": user["username"],
        "name": user["name"],
        "access_token": access_token,
        "token_type": "bearer",
        "message": "Demo login successful"
    }

@router.get("/me")
async def get_current_user_info(user = Depends(get_current_user)):
    """Get current user info."""
    return user

@router.post("/logout")
async def logout():
    """Logout (client-side token removal)."""
    return {"message": "Logged out successfully"}