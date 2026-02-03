from sqlmodel import Field, Relationship, SQLModel
from typing import Optional

from app.models.user import User
from app.models.post import Post

class Comment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    body: str
    
    # Many-to-1 relationship: Many Comments can belong to one User
    owner_id: int = Field(foreign_key="user.id")
    owner: User = Relationship(back_populates="comments")
    
    # Many-to-1 relationship: Many Comments can belong to one Post
    post_id: int = Field(foreign_key="post.id")
    post: Post = Relationship(back_populates="comments")