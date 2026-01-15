from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.security import verify_token, create_access_token
from typing import Optional
import secrets

security = HTTPBearer()

# Demo users for testing
DEMO_USERS = {
    "demo@saiAI.app": {
        "id": 1,
        "email": "demo@saiAI.app",
        "username": "demo",
        "password": "demo123",
        "name": "Demo User"
    },
    "test@example.com": {
        "id": 2,
        "email": "test@example.com",
        "username": "test",
        "password": "test123",
        "name": "Test User"
    },
    "admin@saiAI.app": {
        "id": 3,
        "email": "admin@saiAI.app",
        "username": "admin",
        "password": "admin123",
        "name": "Admin User"
    }
}

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
):
    """Get current authenticated user. Returns demo user if no credentials provided."""
    
    # For demo purposes, return demo user if no credentials
    if credentials is None:
        return {
            "id": 1,
            "email": "demo@saiAI.app",
            "username": "demo",
            "name": "Demo User"
        }
    
    token = credentials.credentials
    if token is None:
        return {
            "id": 1,
            "email": "demo@saiAI.app", 
            "username": "demo",
            "name": "Demo User"
        }
    
    # Try to verify token
    email = verify_token(token)
    if email is None:
        # Token invalid, return demo user
        return {
            "id": 1,
            "email": "demo@saiAI.app",
            "username": "demo",
            "name": "Demo User"
        }
    
    # Return user from demo users or create temp user
    if email in DEMO_USERS:
        return DEMO_USERS[email]
    
    return {
        "id": 1,
        "email": email,
        "username": email.split("@")[0],
        "name": email.split("@")[0].title()
    }

def create_demo_token(email: str) -> str:
    """Create a demo token for testing"""
    return create_access_token(data={"sub": email})

def get_user_by_email(email: str) -> Optional[dict]:
    """Get user by email from demo users"""
    return DEMO_USERS.get(email)

def create_demo_user(email: str, username: str, password: str, name: str) -> dict:
    """Create a new demo user"""
    user_id = len(DEMO_USERS) + 1
    DEMO_USERS[email] = {
        "id": user_id,
        "email": email,
        "username": username,
        "password": password,
        "name": name
    }
    return DEMO_USERS[email]