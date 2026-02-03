from typing import List
from sqlmodel import SQLModel


from app.schemas.user import UserPublic
from app.schemas.comment import CommentPublic


class PostBase(SQLModel):
    title: str
    content: str

class PostCreate(PostBase):
    # For Lab 1, the user must manually specify who they are
    # In Lab 2, we will get this from the auth token
    owner_id: int

class PostPublic(PostBase):
    id: int
    owner_id: int # Send the owner_id

# A special schema for returning a Post with its User
class PostPublicWithOwner(PostPublic):
    owner: UserPublic # Return the nested User object

# A special schema for GET /posts/{id}
# It includes the post, its owner, and all its comments
class PostPublicWithComments(PostPublicWithOwner):
    comments: List[CommentPublic] = []