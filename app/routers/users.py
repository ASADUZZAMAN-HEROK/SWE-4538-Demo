from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select, Session
from typing import List

from app.schemas.user import UserCreate, UserPublic
from app.core.database import get_session
from app.models.user import User 



user_router = APIRouter()

@user_router.post("/users/", response_model=UserPublic)
def create_user(user: UserCreate, session: Session = Depends(get_session)):
    """Creates a new user."""
    # Check if user already exists
    existing = session.exec(select(User).where(User.email == user.email)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    db_user = User.model_validate(user)
    
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@user_router.get("/users/", response_model=List[UserPublic])
def read_users(session: Session = Depends(get_session)):
    """Returns a list of all users."""
    users = session.exec(select(User)).all()
    return users