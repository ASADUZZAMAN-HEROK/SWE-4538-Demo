from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from contextlib import asynccontextmanager 

from app.core.database import create_db_and_tables
from app.routers.comments import comment_router
from app.routers.users import user_router
from app.routers.posts import post_router
from app.routers.auth import auth_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("App is starting up...")
    # This is the code that runs on startup
    create_db_and_tables()
    print("Database tables created.")
    yield # This yield separates startup code from shutdown code
    print("App is shutting down...")
    

# Create the FastAPI app object
# And connect the new lifespan handler
app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(post_router)
app.include_router(comment_router)