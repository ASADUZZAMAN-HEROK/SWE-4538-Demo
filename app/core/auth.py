from argon2 import PasswordHasher
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, status
from sqlmodel import Session, select
from app.core.database import get_session
from app.models.user import User
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
import httpx
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = "http://localhost:8000/auth/google/callback"


password_hasher = PasswordHasher()
security = HTTPBearer()

def hash_password(password: str) -> str:
    print("In hash password:", password)
    return password_hasher.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        password_hasher.verify(hashed_password, plain_password)
        return True
    except Exception as e:
        print("Passverify: ", e)
        return False

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=int(ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# The "Bouncer" Function
def get_current_user(auth: HTTPAuthorizationCredentials = Depends(security), session: Session = Depends(get_session)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token = auth.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = str(payload.get("sub"))
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = session.exec(select(User).where(User.email == email)).first()
    if user is None:
        raise credentials_exception
    return user



async def validate_google_token(code: str) -> str:
    """
    Exchanges the Google Authorization Code for an Access Token and fetches the user's email.
    Returns the user's email.
    """
     
    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        "code": code,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }

    try:
        async with httpx.AsyncClient() as client:
            # POST request to exchange the code
            token_response = await client.post(token_url, data=token_data)
            token_response.raise_for_status() 
            token_json = token_response.json()
            access_token = token_json.get("access_token")

    except httpx.HTTPStatusError as e:
        print(f"Token exchange failed: {e.response.text}")
        raise HTTPException(status_code=400, detail="Invalid Google code or configuration.")
    
    user_info_url = "https://www.googleapis.com/oauth2/v1/userinfo"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        async with httpx.AsyncClient() as client:
            user_response = await client.get(user_info_url, headers=headers)
            user_response.raise_for_status() 
            user_info = user_response.json()
            
            user_email = user_info.get("email")
            
            if not user_email:
                raise HTTPException(status_code=400, detail="Google user info did not return an email.")
            return user_email
            
    except httpx.HTTPStatusError as e:
        print(f"User info fetching failed: {e.response.text}")
        raise HTTPException(status_code=500, detail="Failed to retrieve user data from Google.")


if __name__=='__main__':
    print(hash_password("Test1"))
