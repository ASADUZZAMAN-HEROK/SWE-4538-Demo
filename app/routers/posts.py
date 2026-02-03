from fastapi import APIRouter, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from sqlmodel import select, Session
from typing import List

from app.schemas.post import PostCreate, PostPublic, PostPublicWithComments, PostPublicWithOwner
from app.schemas.comment import CommentCreate, CommentPublicWithUser, CommentPublic
from app.core.database import get_session
from app.core.auth import get_current_user
from app.core.realtimecom import notifier, event_generator, manager
from app.core.cache import redis_client
from app.models.post import Post 
from app.models.user import User
from app.models.comment import Comment
import json




post_router = APIRouter()


@post_router.post("/posts/", response_model=PostPublic)
async def create_post(post: PostCreate, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Creates a new post."""
    new_post = Post(
        title=post.title,
        content=post.content,
        owner_id=current_user.id
    )    

    session.add(new_post)
    session.commit()
    session.refresh(new_post)
    await notifier.notify_all(new_post.title)
    print("Notified post")
    return new_post

@post_router.get("/posts/", response_model=List[PostPublicWithOwner])
def read_posts(session: Session = Depends(get_session)):
    """Returns a list of all posts, including their owners."""
    posts = session.exec(select(Post)).all()
    return posts

@post_router.get("/posts/{post_id}", response_model=PostPublicWithComments)
def read_post(post_id: int, session: Session = Depends(get_session)):
    """Returns a single post by its ID, including its owner and comments."""
    cache_key = f"posts:{post_id}"
    
    cache_data = redis_client.get(cache_key)
    if cache_data:
        print("⚡ Cache HIT! Returning data from Redis.")
        return PostPublicWithComments.model_validate_json(cache_data)
    
    print("🐢 Cache MISS. Querying Database...")
    post = session.get(Post, post_id)
    post_response = PostPublicWithComments.model_validate(post)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    redis_client.setex(
        name=cache_key,
        time=300,
        value=post_response.model_dump_json()
    )
    return post_response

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
async def create_comment(post_id: int, comment: CommentCreate, session: Session = Depends(get_session)):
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
    

    new_comment_data = {
        "type": "comment", # Crucial for the JS switch statement
        "body": db_comment.body,
        "author": user.id # Use the actual username from the DB
    }
    
    try:
        await manager.broadcast_to_post(post_id, new_comment_data)
    except Exception as e:
        print(f"Broadcast failed: {e}")
    return db_comment

@post_router.get("/posts/{post_id}/comments/", response_model=List[CommentPublicWithUser])
def read_comments_for_post(post_id: int, session: Session = Depends(get_session)):
    """Returns all comments for a specific post."""
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return post.comments


@post_router.get("/posts/{post_id}/comment-count/")
def read_comments_for_post(post_id: int, session: Session = Depends(get_session)):
    """Returns all comments for a specific post."""
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return {'post_id': post_id, 'comment_count': len(post.comments)} 

@post_router.get("/stream/new-posts")#, response_model=PostPublic)
async def stream_new_posts(request:Request):
    msg_queue = await notifier.subscribe()
    data = event_generator(request, msg_queue)
    print("------------------------------------------------------------------------ Fetched data")
    return StreamingResponse(data, media_type='text/event-stream')

@post_router.websocket("/ws/posts/{post_id}")
async def websocket_endpoint(websocket: WebSocket, post_id: int):
    # For Task 4, you would verify the token here first
    await manager.connect(websocket, post_id)
    
    try:
        while True:
            # Receive the JSON string from the client
            data = await websocket.receive_text()
            message_data = json.loads(data)

            # Check if it's a typing event
            if message_data.get("type") == "typing":
                # In a real app, get the username from the JWT (Task 4)
                await manager.broadcast_to_post(
                    post_id, 
                    {"type": "typing", "user": "Someone"}, 
                )
    except WebSocketDisconnect:
        manager.disconnect(websocket, post_id)
