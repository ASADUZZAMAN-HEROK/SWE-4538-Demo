from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select, Session
from typing import List

from app.schemas.post import PostCreate, PostPublic, PostPublicWithComments, PostPublicWithOwner
from app.schemas.comment import CommentCreate, CommentPublicWithUser, CommentPublic
from app.core.database import get_session
from app.core.auth import get_current_user
from app.models.post import Post 
from app.models.user import User
from app.models.comment import Comment



post_router = APIRouter()


@post_router.post("/posts/", response_model=PostPublic)
def create_post(post: PostCreate, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Creates a new post."""
    new_post = Post(
        title=post.title,
        content=post.content,
        owner_id=current_user.id
    )    

    session.add(new_post)
    session.commit()
    session.refresh(new_post)
    return new_post

@post_router.get("/posts/", response_model=List[PostPublicWithOwner])
def read_posts(session: Session = Depends(get_session)):
    """Returns a list of all posts, including their owners."""
    posts = session.exec(select(Post)).all()
    return posts

@post_router.get("/posts/{post_id}", response_model=PostPublicWithComments)
def read_post(post_id: int, session: Session = Depends(get_session)):
    """Returns a single post by its ID, including its owner and comments."""
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@post_router.put("/posts/{post_id}", response_model=PostPublic)
def update_post(post_id: int, post_update: PostCreate, session: Session = Depends(get_session)):
    """Updates an existing post."""
    db_post = session.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")

    user = session.get(User, post_update.owner_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")


    update_data = post_update.model_dump(exclude_unset=True)

    db_post.sqlmodel_update(update_data)
    
    session.add(db_post)
    session.commit()
    session.refresh(db_post)
    return db_post

@post_router.delete("/posts/{post_id}")
def delete_post(post_id: int, session: Session = Depends(get_session)):
    """Deletes a post."""
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
        
    session.delete(post)
    session.commit()
    return {"message": "Post deleted successfully"}


@post_router.post("/posts/{post_id}/comments/", response_model=CommentPublic)
def create_comment(post_id: int, comment: CommentCreate, session: Session = Depends(get_session)):
    """Creates a new comment on a specific post."""
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    user = session.get(User, comment.owner_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    db_comment = Comment.model_validate(comment, update={"post_id": post_id})
    
    session.add(db_comment)
    session.commit()
    session.refresh(db_comment)
    return db_comment

@post_router.get("/posts/{post_id}/comments/", response_model=List[CommentPublicWithUser])
def read_comments_for_post(post_id: int, session: Session = Depends(get_session)):
    """Returns all comments for a specific post."""
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return post.comments