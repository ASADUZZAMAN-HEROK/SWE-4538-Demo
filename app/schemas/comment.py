from sqlmodel import SQLModel

from app.schemas.user import UserPublic

class CommentBase(SQLModel):
    body: str

class CommentCreate(CommentBase):
    # For Lab 1, the user must manually specify who they are
    # In Lab 2, we will get this from the auth token
    owner_id: int

class CommentPublic(CommentBase):
    id: int
    owner_id: int # Send the owner_id

# A special schema for returning a Comment with its User
class CommentPublicWithUser(CommentPublic):
    owner: UserPublic # Return the nested User object
