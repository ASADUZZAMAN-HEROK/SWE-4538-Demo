from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from contextlib import asynccontextmanager 

from core.database import create_db_and_tables
from routers.comments import comment_router
from routers.users import user_router
from routers.posts import post_router
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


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
app.add_api_route(user_router)
app.add_api_route(post_router)
app.add_api_route(comment_router)