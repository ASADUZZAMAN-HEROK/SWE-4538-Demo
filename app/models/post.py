from sqlmodel import Field, Relationship, SQLModel
from typing import Optional, List

from user import User
from comment import Comment 

class Post(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    content: str
    
    # Many-to-1 relationship: Many Posts can belong to one User
    owner_id: int = Field(foreign_key="user.id")
    owner: User = Relationship(back_populates="posts")
    
    # 1-to-Many relationship: One Post can have many Comments
    comments: List["Comment"] = Relationship(back_populates="post")