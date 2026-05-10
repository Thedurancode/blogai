"""
CRUD for blog posts.
"""

import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models import Post, User
from app.schemas import PostCreate, PostUpdate, PostOut, PostListOut, MessageOut
from app.auth import get_current_user, get_current_user_optional

router = APIRouter(prefix="/api/posts", tags=["posts"])


@router.get("", response_model=PostListOut)
def list_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str = Query(None, pattern=r"^(draft|published|archived)$"),
    category_id: str = Query(None),
    search: str = Query(None),
    db: Session = Depends(get_db),
):
    """List posts with pagination, optional status/category filtering and search."""
    query = db.query(Post)

    if status:
        query = query.filter(Post.status == status)
    if category_id:
        query = query.filter(Post.category_id == category_id)
    if search:
        like_pattern = f"%{search}%"
        query = query.filter(
            Post.title.ilike(like_pattern) | Post.content.ilike(like_pattern)
        )

    total = query.count()
    items = (
        query.order_by(desc(Post.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PostListOut(items=items, total=total, page=page, page_size=page_size)


@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: str, db: Session = Depends(get_db)):
    """Retrieve a single post by ID."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return post


@router.post("", response_model=PostOut, status_code=status.HTTP_201_CREATED)
def create_post(
    payload: PostCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Create a new post."""
    # Check slug uniqueness
    existing = db.query(Post).filter(Post.slug == payload.slug).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A post with this slug already exists",
        )
    post = Post(
        **payload.model_dump(exclude_unset=True),
        author_id=current_user.id if hasattr(current_user, 'id') and current_user.id and current_user.id != "api-key-user" else None,
        published_at=datetime.datetime.now(datetime.timezone.utc) if payload.status == "published" else None,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


@router.put("/{post_id}", response_model=PostOut)
def update_post(
    post_id: str,
    payload: PostUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Update an existing post."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    update_data = payload.model_dump(exclude_unset=True)

    # If slug changed, check uniqueness
    new_slug = update_data.get("slug")
    if new_slug and new_slug != post.slug:
        slug_exists = db.query(Post).filter(Post.slug == new_slug, Post.id != post_id).first()
        if slug_exists:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A post with this slug already exists",
            )

    # Auto-set published_at when transitioning to published
    if update_data.get("status") == "published" and post.status != "published":
        update_data["published_at"] = datetime.datetime.now(datetime.timezone.utc)

    for field, value in update_data.items():
        setattr(post, field, value)

    db.commit()
    db.refresh(post)
    return post


@router.delete("/{post_id}", response_model=MessageOut)
def delete_post(
    post_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Delete a post."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    db.delete(post)
    db.commit()
    return MessageOut(detail="Post deleted")
