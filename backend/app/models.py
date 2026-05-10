import datetime
import uuid

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Boolean, Integer, Float, JSON
from sqlalchemy.orm import relationship

from app.database import Base


def _uuid():
    return str(uuid.uuid4())


def _utcnow():
    return datetime.datetime.now(datetime.timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=_uuid)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    posts = relationship("Post", back_populates="author", cascade="all, delete-orphan")


class Category(Base):
    __tablename__ = "categories"

    id = Column(String(36), primary_key=True, default=_uuid)
    name = Column(String(100), unique=True, nullable=False, index=True)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    color = Column(String(7), nullable=True)  # hex colour e.g. #ff6600
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    posts = relationship("Post", back_populates="category", cascade="all, delete-orphan")


class Post(Base):
    __tablename__ = "posts"

    id = Column(String(36), primary_key=True, default=_uuid)
    title = Column(String(255), nullable=False)
    slug = Column(String(280), unique=True, nullable=False, index=True)
    content = Column(Text, nullable=False)
    excerpt = Column(Text, nullable=True)
    status = Column(String(20), default="draft", nullable=False, index=True)  # draft | published | archived
    featured_image = Column(String(512), nullable=True)
    tags = Column(JSON, default=list, nullable=True)  # ["tag1", "tag2"]
    view_count = Column(Integer, default=0, nullable=False)
    read_time_minutes = Column(Integer, nullable=True)

    author_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    category_id = Column(String(36), ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)
    published_at = Column(DateTime(timezone=True), nullable=True)

    author = relationship("User", back_populates="posts")
    category = relationship("Category", back_populates="posts")
    schedules = relationship("Schedule", back_populates="post", cascade="all, delete-orphan")


class Schedule(Base):
    """Represents a one-off or recurring schedule entry for post publication."""

    __tablename__ = "schedules"

    id = Column(String(36), primary_key=True, default=_uuid)
    post_id = Column(String(36), ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    scheduled_at = Column(DateTime(timezone=True), nullable=False, index=True)
    status = Column(String(20), default="pending", nullable=False)  # pending | published | failed | cancelled
    recurrency = Column(String(20), nullable=True)  # daily | weekly | monthly | None (one-off)
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    post = relationship("Post", back_populates="schedules")


class Agent(Base):
    """AI agent configuration — each agent can generate/rewrite posts."""

    __tablename__ = "agents"

    id = Column(String(36), primary_key=True, default=_uuid)
    name = Column(String(100), unique=True, nullable=False)
    agent_type = Column(String(50), nullable=False, default="content")  # content | editor | researcher
    provider = Column(String(50), nullable=False, default="openai")  # openai | anthropic | local
    model = Column(String(100), nullable=True)
    system_prompt = Column(Text, nullable=True)
    temperature = Column(Float, default=0.7, nullable=False)
    max_tokens = Column(Integer, default=2048, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    api_key_alias = Column(String(100), nullable=True)  # reference to externally-stored key

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class AnalyticsEvent(Base):
    """Track page views, likes, shares, etc. per post."""

    __tablename__ = "analytics_events"

    id = Column(String(36), primary_key=True, default=_uuid)
    post_id = Column(String(36), ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    event_type = Column(String(50), nullable=False, index=True)  # view | like | share | click
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(512), nullable=True)
    referrer = Column(String(512), nullable=True)
    metadata_ = Column("metadata", JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False, index=True)


class BlogSettings(Base):
    """Blog-level settings — one row per blog instance."""

    __tablename__ = "blog_settings"

    id = Column(String(36), primary_key=True, default=_uuid)
    blog_title = Column(String(255), default="My Blog", nullable=False)
    blog_description = Column(Text, nullable=True)
    blog_logo = Column(String(512), nullable=True)
    custom_domain = Column(String(255), nullable=True, unique=True)
    domain_verified = Column(Boolean, default=False, nullable=False)
    domain_verification_token = Column(String(128), nullable=True)
    timezone = Column(String(50), default="UTC", nullable=False)
    posts_per_page = Column(Integer, default=10, nullable=False)
    enable_comments = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)
