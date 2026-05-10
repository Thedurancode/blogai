"""
BlogAI MCP Server — Model Context Protocol stdio server.

Exposes blog management tools for AI agents (Claude Code, Hermes, etc.).
Connect via: mcp install mcp/server.py  # or add to MCP config directly.

Usage:
    python -m mcp run mcp/server.py
    # Or via MCP client config:
    # { "blogai": { "command": "python", "args": ["-m", "mcp", "run", "/path/to/mcp/server.py"] } }
"""

import json
import os
from typing import Any, Optional

import httpx

# ── Config ───────────────────────────────────────────────────────────────────

BASE_URL = os.getenv("BLOGAI_API_URL", "http://localhost:8000")
API_KEY = os.getenv("BLOGAI_API_KEY", "blogai-dev-key-2026")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}


# ── HTTP helpers ─────────────────────────────────────────────────────────────

async def _api(method: str, path: str, data: dict | None = None) -> dict:
    """Make an authenticated request to the BlogAI API."""
    url = f"{BASE_URL}{path}"
    async with httpx.AsyncClient() as client:
        resp = await client.request(method, url, headers=HEADERS, json=data)
        resp.raise_for_status()
        return resp.json()


# ── MCP Server ───────────────────────────────────────────────────────────────

from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types

server = Server("blogai")


# ── Tool Handlers ────────────────────────────────────────────────────────────


@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        # ── Posts ──
        types.Tool(
            name="blog_create_post",
            description="Create a new blog post (draft). Returns the post ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Post title"},
                    "slug": {"type": "string", "description": "URL slug (unique)"},
                    "content": {"type": "string", "description": "Markdown content"},
                    "excerpt": {"type": "string", "description": "Short excerpt / summary"},
                    "status": {"type": "string", "enum": ["draft", "published", "archived"], "default": "draft"},
                    "tags": {"type": "array", "items": {"type": "string"}, "description": "List of tags"},
                    "category_id": {"type": "string", "description": "Category ID"},
                },
                "required": ["title", "slug", "content"],
            },
        ),
        types.Tool(
            name="blog_update_post",
            description="Update an existing blog post.",
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {"type": "string", "description": "Post ID to update"},
                    "title": {"type": "string"},
                    "slug": {"type": "string"},
                    "content": {"type": "string"},
                    "excerpt": {"type": "string"},
                    "status": {"type": "string", "enum": ["draft", "published", "archived"]},
                    "tags": {"type": "array", "items": {"type": "string"}},
                    "category_id": {"type": "string"},
                },
                "required": ["post_id"],
            },
        ),
        types.Tool(
            name="blog_publish_post",
            description="Publish a draft post immediately.",
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {"type": "string", "description": "Post ID to publish"},
                },
                "required": ["post_id"],
            },
        ),
        types.Tool(
            name="blog_get_post",
            description="Get a single blog post by ID or slug.",
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {"type": "string", "description": "Post ID"},
                    "slug": {"type": "string", "description": "Post slug (alternative lookup)"},
                },
            },
        ),
        types.Tool(
            name="blog_list_posts",
            description="List all blog posts with pagination and optional filters.",
            inputSchema={
                "type": "object",
                "properties": {
                    "page": {"type": "integer", "default": 1},
                    "page_size": {"type": "integer", "default": 20},
                    "status": {"type": "string", "enum": ["draft", "published", "archived"]},
                    "category_id": {"type": "string"},
                    "search": {"type": "string", "description": "Search in title/content"},
                },
            },
        ),
        types.Tool(
            name="blog_delete_post",
            description="Delete a blog post permanently.",
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {"type": "string", "description": "Post ID to delete"},
                },
                "required": ["post_id"],
            },
        ),
        # ── Categories ──
        types.Tool(
            name="blog_create_category",
            description="Create a new category.",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Category name"},
                    "slug": {"type": "string", "description": "URL slug"},
                    "description": {"type": "string"},
                    "color": {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$", "description": "Hex color e.g. #ff6600"},
                },
                "required": ["name", "slug"],
            },
        ),
        types.Tool(
            name="blog_list_categories",
            description="List all blog categories.",
            inputSchema={"type": "object", "properties": {}},
        ),
        # ── Schedule ──
        types.Tool(
            name="blog_schedule_post",
            description="Schedule a post for future publication.",
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {"type": "string", "description": "Post ID to schedule"},
                    "scheduled_at": {"type": "string", "description": "ISO 8601 datetime to publish"},
                    "recurrency": {"type": "string", "enum": ["daily", "weekly", "monthly"], "description": "Optional recurrency pattern"},
                },
                "required": ["post_id", "scheduled_at"],
            },
        ),
        types.Tool(
            name="blog_list_schedules",
            description="List all scheduled publications.",
            inputSchema={
                "type": "object",
                "properties": {
                    "status": {"type": "string", "enum": ["pending", "published", "failed", "cancelled"]},
                    "post_id": {"type": "string"},
                },
            },
        ),
        types.Tool(
            name="blog_cancel_schedule",
            description="Cancel a scheduled publication.",
            inputSchema={
                "type": "object",
                "properties": {
                    "schedule_id": {"type": "string", "description": "Schedule entry ID to cancel"},
                },
                "required": ["schedule_id"],
            },
        ),
        # ── Agents ──
        types.Tool(
            name="blog_list_agents",
            description="List all configured AI agents.",
            inputSchema={
                "type": "object",
                "properties": {
                    "agent_type": {"type": "string", "enum": ["content", "editor", "researcher"]},
                    "is_active": {"type": "boolean"},
                },
            },
        ),
        types.Tool(
            name="blog_register_agent",
            description="Register a new AI agent configuration.",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Agent name"},
                    "agent_type": {"type": "string", "enum": ["content", "editor", "researcher"], "default": "content"},
                    "provider": {"type": "string", "enum": ["openai", "anthropic", "local"], "default": "openai"},
                    "model": {"type": "string", "description": "Model name e.g. gpt-4o"},
                    "system_prompt": {"type": "string", "description": "System prompt for this agent"},
                    "temperature": {"type": "number", "default": 0.7},
                    "max_tokens": {"type": "integer", "default": 2048},
                },
                "required": ["name"],
            },
        ),
        # ── Analytics ──
        types.Tool(
            name="blog_get_analytics",
            description="Get analytics for a specific post.",
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {"type": "string", "description": "Post ID to get analytics for"},
                },
                "required": ["post_id"],
            },
        ),
        types.Tool(
            name="blog_track_event",
            description="Track a page view, like, share, or click event.",
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {"type": "string"},
                    "event_type": {"type": "string", "enum": ["view", "like", "share", "click"]},
                    "ip_address": {"type": "string"},
                    "user_agent": {"type": "string"},
                    "referrer": {"type": "string"},
                },
                "required": ["post_id", "event_type"],
            },
        ),
        # ── Settings / Domain ──
        types.Tool(
            name="blog_get_settings",
            description="Get current blog settings (title, description, domain, etc.).",
            inputSchema={"type": "object", "properties": {}},
        ),
        types.Tool(
            name="blog_update_settings",
            description="Update blog settings including custom domain.",
            inputSchema={
                "type": "object",
                "properties": {
                    "blog_title": {"type": "string", "description": "Blog title"},
                    "blog_description": {"type": "string", "description": "Blog description / tagline"},
                    "custom_domain": {"type": "string", "description": "Custom domain (e.g. blog.example.com)"},
                    "timezone": {"type": "string", "description": "Timezone (e.g. America/New_York)"},
                    "posts_per_page": {"type": "integer", "description": "Posts per page"},
                    "enable_comments": {"type": "boolean", "description": "Enable comments"},
                },
            },
        ),
        types.Tool(
            name="blog_verify_domain",
            description="Verify a custom domain by checking DNS TXT record.",
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {"type": "string", "description": "Domain to verify (must match custom_domain setting)"},
                },
                "required": ["domain"],
            },
        ),
        types.Tool(
            name="blog_get_domain_record",
            description="Get the DNS TXT record needed for domain verification.",
            inputSchema={"type": "object", "properties": {}},
        ),
    ]


@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict[str, Any] | None
) -> list[types.TextContent]:
    if arguments is None:
        arguments = {}

    try:
        match name:
            # ── Posts ──
            case "blog_create_post":
                data = await _api("POST", "/api/posts", data={
                    "title": arguments["title"],
                    "slug": arguments["slug"],
                    "content": arguments["content"],
                    "excerpt": arguments.get("excerpt"),
                    "status": arguments.get("status", "draft"),
                    "tags": arguments.get("tags", []),
                    "category_id": arguments.get("category_id"),
                })
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_update_post":
                post_id = arguments.pop("post_id")
                data = await _api("PUT", f"/api/posts/{post_id}", data=arguments)
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_publish_post":
                post_id = arguments["post_id"]
                data = await _api("PUT", f"/api/posts/{post_id}", data={"status": "published"})
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_get_post":
                post_id = arguments.get("post_id")
                slug = arguments.get("slug")
                if post_id:
                    data = await _api("GET", f"/api/posts/{post_id}")
                elif slug:
                    posts = await _api("GET", f"/api/posts?search={slug}")
                    matches = [p for p in posts.get("items", []) if p.get("slug") == slug]
                    data = matches[0] if matches else {"error": "Post not found"}
                else:
                    data = {"error": "Provide post_id or slug"}
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_list_posts":
                params = "&".join(f"{k}={v}" for k, v in arguments.items())
                data = await _api("GET", f"/api/posts?{params}" if params else "/api/posts")
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_delete_post":
                data = await _api("DELETE", f"/api/posts/{arguments['post_id']}")
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            # ── Categories ──
            case "blog_create_category":
                data = await _api("POST", "/api/categories", data=arguments)
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_list_categories":
                data = await _api("GET", "/api/categories")
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            # ── Schedule ──
            case "blog_schedule_post":
                data = await _api("POST", "/api/schedules", data=arguments)
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_list_schedules":
                params = "&".join(f"{k}={v}" for k, v in arguments.items())
                data = await _api("GET", f"/api/schedules?{params}" if params else "/api/schedules")
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_cancel_schedule":
                sched_id = arguments["schedule_id"]
                data = await _api("PUT", f"/api/schedules/{sched_id}", data={"status": "cancelled"})
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            # ── Agents ──
            case "blog_list_agents":
                params = "&".join(f"{k}={v}" for k, v in arguments.items())
                data = await _api("GET", f"/api/agents?{params}" if params else "/api/agents")
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_register_agent":
                data = await _api("POST", "/api/agents", data=arguments)
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            # ── Analytics ──
            case "blog_get_analytics":
                post_id = arguments["post_id"]
                data = await _api("GET", f"/api/posts/{post_id}")
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_track_event":
                data = await _api("POST", "/api/analytics", data=arguments)
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            # ── Settings / Domain ──
            case "blog_get_settings":
                data = await _api("GET", "/api/settings")
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_update_settings":
                data = await _api("PUT", "/api/settings", data=arguments)
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_verify_domain":
                data = await _api("POST", "/api/settings/verify-domain", data=arguments)
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case "blog_get_domain_record":
                data = await _api("GET", "/api/settings/domain-record")
                return [types.TextContent(type="text", text=json.dumps(data, indent=2))]

            case _:
                return [types.TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]

    except httpx.HTTPStatusError as e:
        body = e.response.text
        return [types.TextContent(type="text", text=json.dumps({"error": f"API error {e.response.status_code}", "detail": body}, indent=2))]
    except Exception as e:
        return [types.TextContent(type="text", text=json.dumps({"error": str(e)}, indent=2))]


# ── Main ─────────────────────────────────────────────────────────────────────

async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="blogai",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
