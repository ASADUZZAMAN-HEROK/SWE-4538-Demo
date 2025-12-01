from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.schemas.comment import CommentCreate, CommentPublicWithUser, CommentPublic
from app.core.database import get_session
from app.models.post import Post 
from app.models.user import User
from app.models.comment import Comment


comment_router = APIRouter()

@comment_router.get("/comments/{comment_id}", response_model=CommentPublicWithUser)
def read_comment(comment_id: int, session: Session = Depends(get_session)):
    """Returns a single comment by its ID."""
    comment = session.get(Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment

@comment_router.put("/comments/{comment_id}", response_model=CommentPublic)
def update_comment(comment_id: int, comment_update: CommentCreate, session: Session = Depends(get_session)):
    """Updates an existing comment."""
    db_comment = session.get(Comment, comment_id)
    if not db_comment:
        raise HTTPException(status_code=404, detail="Comment not found")

    user = session.get(User, comment_update.owner_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    update_data = comment_update.model_dump(exclude_unset=True)
    db_comment.sqlmodel_update(update_data)
    
    session.add(db_comment)
    session.commit()
    session.refresh(db_comment)
    return db_comment

@comment_router.delete("/comments/{comment_id}")
def delete_comment(comment_id: int, session: Session = Depends(get_session)):
    """Deletes a comment."""
    comment = session.get(Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
        
    session.delete(comment)
    session.commit()
    return {"message": "Comment deleted successfully"}