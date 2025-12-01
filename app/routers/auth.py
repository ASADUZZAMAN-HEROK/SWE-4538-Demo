from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.schemas.user import UserPublic, UserCreate, Token
from app.core.database import get_session
from app.models.user import User
from app.core.auth import hash_password, verify_password, create_access_token

auth_router = APIRouter()


@auth_router.post("/auth/register", response_model=UserPublic)
def register_user(new_user:UserCreate, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email==new_user.email)).first()
    if user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hash_pswd = hash_password(new_user.password)
    user = User(email=new_user.email, password_hash=hash_pswd)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

@auth_router.post("/auth/login",response_model=Token)
def login_user(user_data:UserCreate, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == user_data.email)).first()
    if not user or not verify_password(user_data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    
    access_token = create_access_token(data = {'sub':user.email})

    return Token(access_token=access_token,token_type='bearer')
