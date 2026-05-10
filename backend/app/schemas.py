import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


# ── Helpers ──────────────────────────────────────────────────────────────────

def _utcnow() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


# ── User ─────────────────────────────────────────────────────────────────────

class UserBase(BaseModel):
    username: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., max_length=255)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=255)


class UserOut(UserBase):
    id: str
    is_active: bool
    created_at: datetime.datetime
    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── Category ─────────────────────────────────────────────────────────────────

class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    slug: str = Field(..., min_length=1, max_length=120)
    description: Optional[str] = None
    color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    slug: Optional[str] = Field(None, min_length=1, max_length=120)
    description: Optional[str] = None
    color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")


class CategoryOut(CategoryBase):
    id: str
    created_at: datetime.datetime
    model_config = ConfigDict(from_attributes=True)


# ── Post ─────────────────────────────────────────────────────────────────────

class PostBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=280)
    content: str = Field(...)
    excerpt: Optional[str] = None
    status: str = Field("draft", pattern=r"^(draft|published|archived)$")
    featured_image: Optional[str] = None
    tags: Optional[list[str]] = None
    read_time_minutes: Optional[int] = None
    category_id: Optional[str] = None


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    slug: Optional[str] = Field(None, min_length=1, max_length=280)
    content: Optional[str] = None
    excerpt: Optional[str] = None
    status: Optional[str] = Field(None, pattern=r"^(draft|published|archived)$")
    featured_image: Optional[str] = None
    tags: Optional[list[str]] = None
    read_time_minutes: Optional[int] = None
    category_id: Optional[str] = None


class PostOut(PostBase):
    id: str
    author_id: Optional[str]
    view_count: int
    created_at: datetime.datetime
    updated_at: datetime.datetime
    published_at: Optional[datetime.datetime] = None
    model_config = ConfigDict(from_attributes=True)


class PostListOut(BaseModel):
    items: list[PostOut]
    total: int
    page: int = 1
    page_size: int = 20


# ── Schedule ─────────────────────────────────────────────────────────────────

class ScheduleBase(BaseModel):
    post_id: str
    scheduled_at: datetime.datetime
    recurrency: Optional[str] = Field(None, pattern=r"^(daily|weekly|monthly)?$")


class ScheduleCreate(ScheduleBase):
    pass


class ScheduleUpdate(BaseModel):
    scheduled_at: Optional[datetime.datetime] = None
    status: Optional[str] = Field(None, pattern=r"^(pending|published|failed|cancelled)$")
    recurrency: Optional[str] = Field(None, pattern=r"^(daily|weekly|monthly)?$")


class ScheduleOut(ScheduleBase):
    id: str
    status: str
    error_message: Optional[str] = None
    created_at: datetime.datetime
    updated_at: datetime.datetime
    model_config = ConfigDict(from_attributes=True)


# ── Agent ────────────────────────────────────────────────────────────────────

class AgentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    agent_type: str = Field("content", pattern=r"^(content|editor|researcher)$")
    provider: str = Field("openai", pattern=r"^(openai|anthropic|local)$")
    model: Optional[str] = None
    system_prompt: Optional[str] = None
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(2048, ge=64, le=128_000)
    is_active: bool = True
    api_key_alias: Optional[str] = None


class AgentCreate(AgentBase):
    pass


class AgentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    agent_type: Optional[str] = Field(None, pattern=r"^(content|editor|researcher)$")
    provider: Optional[str] = Field(None, pattern=r"^(openai|anthropic|local)$")
    model: Optional[str] = None
    system_prompt: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=64, le=128_000)
    is_active: Optional[bool] = None
    api_key_alias: Optional[str] = None


class AgentOut(AgentBase):
    id: str
    created_at: datetime.datetime
    updated_at: datetime.datetime
    model_config = ConfigDict(from_attributes=True)


# ── Analytics ────────────────────────────────────────────────────────────────

class AnalyticsEventCreate(BaseModel):
    post_id: str
    event_type: str = Field(..., pattern=r"^(view|like|share|click)$")
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    referrer: Optional[str] = None
    metadata: Optional[dict] = None


class AnalyticsEventOut(BaseModel):
    id: str
    post_id: str
    event_type: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    referrer: Optional[str] = None
    metadata: Optional[dict] = None
    created_at: datetime.datetime
    model_config = ConfigDict(from_attributes=True)


# ── Generic ──────────────────────────────────────────────────────────────────

class MessageOut(BaseModel):
    detail: str


# ── Blog Settings ────────────────────────────────────────────────────────────

class BlogSettingsOut(BaseModel):
    id: str
    blog_title: str
    blog_description: Optional[str] = None
    blog_logo: Optional[str] = None
    custom_domain: Optional[str] = None
    domain_verified: bool
    domain_verification_token: Optional[str] = None
    timezone: str
    posts_per_page: int
    enable_comments: bool
    created_at: datetime.datetime
    updated_at: datetime.datetime
    model_config = ConfigDict(from_attributes=True)


class BlogSettingsUpdate(BaseModel):
    blog_title: Optional[str] = Field(None, min_length=1, max_length=255)
    blog_description: Optional[str] = None
    blog_logo: Optional[str] = None
    custom_domain: Optional[str] = None
    timezone: Optional[str] = None
    posts_per_page: Optional[int] = Field(None, ge=1, le=100)
    enable_comments: Optional[bool] = None


class DomainVerifyRequest(BaseModel):
    domain: str = Field(..., min_length=3, max_length=255)


class DomainVerifyResponse(BaseModel):
    domain: str
    verified: bool
    verification_token: Optional[str] = None
    dns_record: Optional[str] = None
    message: str
