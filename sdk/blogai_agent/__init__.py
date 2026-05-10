"""
BlogAI Agent SDK — Python library for AI agents to manage the blog.

Usage:
    from blogai_agent import BlogClient

    client = BlogClient(api_key="blogai-dev-key-2026")
    client.create_post(title="Hello", slug="hello", content="# Hello world")
    client.publish_post(post_id="...")
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Optional

try:
    import httpx
except ImportError:
    httpx = None  # type: ignore

_API_ERROR = (
    "httpx is required. Install it with: pip install blogai-agent[cli] or pip install httpx"
)


class BlogClient:
    """Client for the BlogAI API. Designed for AI agent consumption.

    Example:
        client = BlogClient()
        post = client.create_post("My Post", "my-post", "# Hello")
        client.publish_post(post["id"])
    """

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        timeout: float = 30.0,
    ):
        self.base_url = (base_url or os.getenv("BLOGAI_API_URL", "http://localhost:8000")).rstrip("/")
        self.api_key = api_key or os.getenv("BLOGAI_API_KEY", "blogai-dev-key-2026")
        self.timeout = timeout
        self._headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _request(self, method: str, path: str, data: dict | None = None) -> dict:
        if httpx is None:
            raise ImportError(_API_ERROR)
        url = f"{self.base_url}{path}"
        resp = httpx.request(method, url, headers=self._headers, json=data, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    # ── Posts ────────────────────────────────────────────────────────────────

    def create_post(
        self,
        title: str,
        slug: str,
        content: str,
        excerpt: str | None = None,
        status: str = "draft",
        tags: list[str] | None = None,
        category_id: str | None = None,
        featured_image: str | None = None,
    ) -> dict:
        """Create a new blog post."""
        return self._request("POST", "/api/posts", data={
            "title": title,
            "slug": slug,
            "content": content,
            "excerpt": excerpt,
            "status": status,
            "tags": tags or [],
            "category_id": category_id,
            "featured_image": featured_image,
        })

    def update_post(self, post_id: str, **kwargs) -> dict:
        """Update an existing blog post."""
        return self._request("PUT", f"/api/posts/{post_id}", data=kwargs)

    def publish_post(self, post_id: str) -> dict:
        """Publish a draft post immediately."""
        return self._request("PUT", f"/api/posts/{post_id}", data={"status": "published"})

    def archive_post(self, post_id: str) -> dict:
        """Archive a published post."""
        return self._request("PUT", f"/api/posts/{post_id}", data={"status": "archived"})

    def get_post(self, post_id: str) -> dict:
        """Get a single post by ID."""
        return self._request("GET", f"/api/posts/{post_id}")

    def get_post_by_slug(self, slug: str) -> dict | None:
        """Get a single post by slug."""
        result = self._request("GET", f"/api/posts?search={slug}")
        matches = [p for p in result.get("items", []) if p.get("slug") == slug]
        return matches[0] if matches else None

    def list_posts(
        self,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
        category_id: str | None = None,
        search: str | None = None,
    ) -> dict:
        """List posts with pagination and filters."""
        params = f"page={page}&page_size={page_size}"
        if status:
            params += f"&status={status}"
        if category_id:
            params += f"&category_id={category_id}"
        if search:
            params += f"&search={search}"
        return self._request("GET", f"/api/posts?{params}")

    def delete_post(self, post_id: str) -> dict:
        """Delete a post permanently."""
        return self._request("DELETE", f"/api/posts/{post_id}")

    # ── Categories ───────────────────────────────────────────────────────────

    def create_category(
        self,
        name: str,
        slug: str,
        description: str | None = None,
        color: str | None = None,
    ) -> dict:
        """Create a new category."""
        return self._request("POST", "/api/categories", data={
            "name": name,
            "slug": slug,
            "description": description,
            "color": color,
        })

    def list_categories(self) -> list[dict]:
        """List all categories."""
        return self._request("GET", "/api/categories")  # type: ignore

    def delete_category(self, category_id: str) -> dict:
        """Delete a category."""
        return self._request("DELETE", f"/api/categories/{category_id}")

    # ── Schedule ─────────────────────────────────────────────────────────────

    def schedule_post(
        self,
        post_id: str,
        scheduled_at: str | datetime,
        recurrency: str | None = None,
    ) -> dict:
        """Schedule a post for future publication.

        Args:
            post_id: Post ID to schedule.
            scheduled_at: ISO 8601 datetime string or datetime object.
            recurrency: None (one-off), "daily", "weekly", or "monthly".
        """
        if isinstance(scheduled_at, datetime):
            scheduled_at = scheduled_at.isoformat()
        return self._request("POST", "/api/schedules", data={
            "post_id": post_id,
            "scheduled_at": scheduled_at,
            "recurrency": recurrency,
        })

    def list_schedules(self, status: str | None = None, post_id: str | None = None) -> list[dict]:
        """List scheduled publications."""
        params = ""
        if status:
            params += f"&status={status}"
        if post_id:
            params += f"&post_id={post_id}"
        return self._request("GET", f"/api/schedules?{params.lstrip('&')}" if params else "/api/schedules")

    def cancel_schedule(self, schedule_id: str) -> dict:
        """Cancel a scheduled publication."""
        return self._request("PUT", f"/api/schedules/{schedule_id}", data={"status": "cancelled"})

    # ── Agents ───────────────────────────────────────────────────────────────

    def register_agent(
        self,
        name: str,
        agent_type: str = "content",
        provider: str = "openai",
        model: str | None = None,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> dict:
        """Register a new AI agent."""
        return self._request("POST", "/api/agents", data={
            "name": name,
            "agent_type": agent_type,
            "provider": provider,
            "model": model,
            "system_prompt": system_prompt,
            "temperature": temperature,
            "max_tokens": max_tokens,
        })

    def list_agents(self, agent_type: str | None = None, is_active: bool | None = None) -> list[dict]:
        """List all configured AI agents."""
        params = ""
        if agent_type:
            params += f"&agent_type={agent_type}"
        if is_active is not None:
            params += f"&is_active={str(is_active).lower()}"
        path = f"/api/agents?{params.lstrip('&')}" if params else "/api/agents"
        return self._request("GET", path)

    def delete_agent(self, agent_id: str) -> dict:
        """Delete an agent configuration."""
        return self._request("DELETE", f"/api/agents/{agent_id}")

    # ── Analytics ────────────────────────────────────────────────────────────

    def track_event(
        self,
        post_id: str,
        event_type: str,
        ip_address: str | None = None,
        user_agent: str | None = None,
        referrer: str | None = None,
    ) -> dict:
        """Track a view, like, share, or click event."""
        return self._request("POST", "/api/analytics", data={
            "post_id": post_id,
            "event_type": event_type,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "referrer": referrer,
        })

    # ── Settings / Domain ───────────────────────────────────────────────────

    def get_settings(self) -> dict:
        """Get current blog settings."""
        return self._request("GET", "/api/settings")

    def update_settings(self, **kwargs) -> dict:
        """Update blog settings including custom domain.

        Args:
            blog_title: Blog title
            blog_description: Blog description
            custom_domain: Custom domain (e.g. blog.example.com)
            timezone: Timezone string (e.g. America/New_York)
            posts_per_page: Posts per page
            enable_comments: Enable comments flag
            blog_logo: URL to blog logo
        """
        return self._request("PUT", "/api/settings", data=kwargs)

    def set_custom_domain(self, domain: str) -> dict:
        """Set a custom domain for the blog.

        This sets the domain and generates a verification token.
        You must add a TXT record to your DNS before verification.
        """
        return self._request("PUT", "/api/settings", data={"custom_domain": domain})

    def verify_domain(self, domain: str) -> dict:
        """Verify a custom domain by checking DNS TXT record.

        Returns:
            dict with 'verified' boolean and instructions.
        """
        return self._request("POST", "/api/settings/verify-domain", data={"domain": domain})

    def get_domain_record(self) -> dict:
        """Get the DNS TXT record needed for domain verification.

        Returns:
            dict with 'dns_record' (the TXT record value to add),
            'verification_token', and 'verified' status.
        """
        return self._request("GET", "/api/settings/domain-record")

    # ── Convenience ──────────────────────────────────────────────────────────

    def health_check(self) -> dict:
        """Check if the API is running."""
        return self._request("GET", "/api/health")

    def __repr__(self) -> str:
        return f"<BlogClient url={self.base_url!r}>"
