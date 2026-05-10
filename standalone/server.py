"""
BlogAI Standalone MCP Server — Self-contained blog platform.

Runs without any external dependencies (the FastAPI backend).
Uses SQLite directly. Perfect for AI agents that want a simple blog.

Usage:
    python standalone/server.py
    # Then connect MCP clients to stdio
"""

import json
import logging
import os
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from mcp.server import FastMCP

logger = logging.getLogger("blogai.standalone")

# ── Database ──────────────────────────────────────────────────────────────────

DB_PATH = os.environ.get("BLOGAI_DB_PATH", str(Path.home() / ".blogai" / "blogai.db"))


def get_db() -> sqlite3.Connection:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db() -> None:
    conn = get_db()
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS categories (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT NOT NULL UNIQUE,
                slug        TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT '',
                created_at  TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS posts (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                title        TEXT NOT NULL,
                slug         TEXT NOT NULL UNIQUE,
                content      TEXT NOT NULL DEFAULT '',
                excerpt      TEXT DEFAULT '',
                status       TEXT NOT NULL DEFAULT 'draft'
                             CHECK (status IN ('draft','published','scheduled','archived')),
                category_id  INTEGER REFERENCES categories(id) ON DELETE SET NULL,
                tags         TEXT DEFAULT '[]',
                published_at TEXT,
                created_at   TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at   TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS schedule_queue (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id     INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
                action      TEXT NOT NULL DEFAULT 'publish'
                            CHECK (action IN ('publish','unpublish','archive')),
                execute_at  TEXT NOT NULL,
                status      TEXT NOT NULL DEFAULT 'pending'
                            CHECK (status IN ('pending','processing','done','failed')),
                error_msg   TEXT DEFAULT NULL,
                created_at  TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE INDEX IF NOT EXISTS idx_posts_status ON posts(status);
            CREATE INDEX IF NOT EXISTS idx_schedule_status ON schedule_queue(status, execute_at);
        """)
        conn.commit()
    finally:
        conn.close()


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    if row is None:
        return None
    d = dict(row)
    if "tags" in d and isinstance(d["tags"], str):
        try:
            d["tags"] = json.loads(d["tags"])
        except (json.JSONDecodeError, TypeError):
            d["tags"] = []
    return d


def _slugify(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_]+", "-", s)
    s = re.sub(r"-+", "-", s)
    return s.strip("-")


def _now() -> str:
    return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")


def _ok(data: Any = None, message: str = "ok") -> dict:
    return {"success": True, "message": message, "data": data}


def _err(message: str, code: int = 400) -> dict:
    return {"success": False, "message": message, "code": code}


# ── MCP Server ──────────────────────────────────────────────────────────────

mcp = FastMCP(
    name="blogai-standalone",
    instructions="BlogAI standalone MCP server — manage a blog directly via SQLite.",
    log_level=os.environ.get("BLOGAI_LOG_LEVEL", "INFO").upper(),
)


# ── Posts ────────────────────────────────────────────────────────────────────

@mcp.tool(name="posts_create", description="Create a new blog post")
def posts_create(
    title: str,
    content: str = "",
    status: str = "draft",
    category_id: int | None = None,
    tags: list[str] | None = None,
    excerpt: str = "",
    slug: str | None = None,
) -> dict:
    actual_slug = slug or _slugify(title)
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM posts WHERE slug = ?", (actual_slug,)).fetchone()
        if existing:
            return _err(f"Slug '{actual_slug}' already exists", 409)
        published_at = _now() if status == "published" else None
        cur = conn.execute(
            "INSERT INTO posts (title, slug, content, excerpt, status, category_id, tags, published_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (title, actual_slug, content, excerpt, status, category_id, json.dumps(tags or []), published_at),
        )
        conn.commit()
        post = conn.execute("SELECT * FROM posts WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _ok(row_to_dict(post), f"Post '{title}' created")
    finally:
        conn.close()


@mcp.tool(name="posts_get", description="Get a single post by ID or slug")
def posts_get(id: int | None = None, slug: str | None = None) -> dict:
    if not id and not slug:
        return _err("Provide 'id' or 'slug'", 400)
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM posts WHERE id = ?" if id else "SELECT * FROM posts WHERE slug = ?", (id or slug,)).fetchone()
        if not row:
            return _err("Post not found", 404)
        return _ok(row_to_dict(row))
    finally:
        conn.close()


@mcp.tool(name="posts_update", description="Update an existing blog post")
def posts_update(id: int, **kwargs) -> dict:
    conn = get_db()
    try:
        existing = conn.execute("SELECT * FROM posts WHERE id = ?", (id,)).fetchone()
        if not existing:
            return _err("Post not found", 404)
        fields, values = [], []
        for key in ("title", "content", "excerpt", "status"):
            if key in kwargs and kwargs[key] is not None:
                fields.append(f"{key} = ?")
                values.append(kwargs[key])
        if "category_id" in kwargs and kwargs["category_id"] is not None:
            fields.append("category_id = ?")
            values.append(kwargs["category_id"])
        if "slug" in kwargs and kwargs["slug"] is not None:
            clash = conn.execute("SELECT id FROM posts WHERE slug = ? AND id != ?", (kwargs["slug"], id)).fetchone()
            if clash:
                return _err(f"Slug '{kwargs['slug']}' already in use", 409)
            fields.append("slug = ?")
            values.append(kwargs["slug"])
        if "tags" in kwargs and kwargs["tags"] is not None:
            fields.append("tags = ?")
            values.append(json.dumps(kwargs["tags"]))
        if not fields:
            return _err("No fields to update", 400)
        fields.append("updated_at = ?")
        values.append(_now())
        values.append(id)
        conn.execute(f"UPDATE posts SET {', '.join(fields)} WHERE id = ?", values)
        conn.commit()
        post = conn.execute("SELECT * FROM posts WHERE id = ?", (id,)).fetchone()
        return _ok(row_to_dict(post), "Post updated")
    finally:
        conn.close()


@mcp.tool(name="posts_delete", description="Delete a blog post by ID or slug")
def posts_delete(id: int | None = None, slug: str | None = None) -> dict:
    if not id and not slug:
        return _err("Provide 'id' or 'slug'", 400)
    conn = get_db()
    try:
        row = conn.execute("SELECT id, title FROM posts WHERE id = ?" if id else "SELECT id, title FROM posts WHERE slug = ?", (id or slug,)).fetchone()
        if not row:
            return _err("Post not found", 404)
        conn.execute("DELETE FROM posts WHERE id = ?", (row["id"],))
        conn.commit()
        return _ok(None, f"Post '{row['title']}' deleted")
    finally:
        conn.close()


@mcp.tool(name="posts_list", description="List posts with optional filters")
def posts_list(status: str | None = None, category_id: int | None = None, tag: str | None = None, limit: int = 50, offset: int = 0) -> dict:
    conn = get_db()
    try:
        conditions, values = [], []
        if status:
            conditions.append("p.status = ?"); values.append(status)
        if category_id is not None:
            conditions.append("p.category_id = ?"); values.append(category_id)
        if tag:
            conditions.append("p.tags LIKE ?"); values.append(f'%"{tag}"%')
        where = "WHERE " + " AND ".join(conditions) if conditions else ""
        rows = conn.execute(
            f"SELECT p.*, c.name as category_name FROM posts p LEFT JOIN categories c ON p.category_id = c.id {where} ORDER BY p.created_at DESC LIMIT ? OFFSET ?",
            (*values, min(limit, 500), offset),
        ).fetchall()
        return _ok([row_to_dict(r) for r in rows])
    finally:
        conn.close()


# ── Categories ────────────────────────────────────────────────────────────────

@mcp.tool(name="categories_create", description="Create a new category")
def categories_create(name: str, slug: str | None = None, description: str = "") -> dict:
    actual_slug = slug or _slugify(name)
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM categories WHERE name = ? OR slug = ?", (name, actual_slug)).fetchone()
        if existing:
            return _err(f"Category '{name}' already exists", 409)
        cur = conn.execute("INSERT INTO categories (name, slug, description) VALUES (?, ?, ?)", (name, actual_slug, description))
        conn.commit()
        cat = conn.execute("SELECT * FROM categories WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _ok(row_to_dict(cat), f"Category '{name}' created")
    finally:
        conn.close()


@mcp.tool(name="categories_list", description="List all categories with post counts")
def categories_list(limit: int = 100, offset: int = 0) -> dict:
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT c.*, COUNT(p.id) as post_count FROM categories c LEFT JOIN posts p ON p.category_id = c.id GROUP BY c.id ORDER BY c.name ASC LIMIT ? OFFSET ?",
            (min(limit, 500), offset),
        ).fetchall()
        return _ok([row_to_dict(r) for r in rows])
    finally:
        conn.close()


@mcp.tool(name="categories_delete", description="Delete a category")
def categories_delete(id: int) -> dict:
    conn = get_db()
    try:
        existing = conn.execute("SELECT id, name FROM categories WHERE id = ?", (id,)).fetchone()
        if not existing:
            return _err("Category not found", 404)
        conn.execute("UPDATE posts SET category_id = NULL, updated_at = ? WHERE category_id = ?", (_now(), id))
        conn.execute("DELETE FROM categories WHERE id = ?", (id,))
        conn.commit()
        return _ok(None, f"Category '{existing['name']}' deleted")
    finally:
        conn.close()


# ── Schedule ──────────────────────────────────────────────────────────────────

@mcp.tool(name="schedule_create", description="Schedule a post action at a future time")
def schedule_create(post_id: int, execute_at: str, action: str = "publish") -> dict:
    conn = get_db()
    try:
        post = conn.execute("SELECT id, title FROM posts WHERE id = ?", (post_id,)).fetchone()
        if not post:
            return _err("Post not found", 404)
        try:
            datetime.fromisoformat(execute_at)
        except ValueError:
            return _err(f"Invalid datetime: {execute_at}. Use ISO-8601.", 400)
        cur = conn.execute("INSERT INTO schedule_queue (post_id, action, execute_at) VALUES (?, ?, ?)", (post_id, action, execute_at))
        conn.commit()
        entry = conn.execute("SELECT * FROM schedule_queue WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _ok(row_to_dict(entry), f"Post #{post_id} scheduled for {action} at {execute_at}")
    finally:
        conn.close()


@mcp.tool(name="schedule_list", description="List scheduled actions")
def schedule_list(status: str | None = None, limit: int = 50) -> dict:
    conn = get_db()
    try:
        if status:
            rows = conn.execute("SELECT sq.*, p.title as post_title FROM schedule_queue sq JOIN posts p ON sq.post_id = p.id WHERE sq.status = ? ORDER BY sq.execute_at ASC LIMIT ?", (status, min(limit, 500))).fetchall()
        else:
            rows = conn.execute("SELECT sq.*, p.title as post_title FROM schedule_queue sq JOIN posts p ON sq.post_id = p.id ORDER BY sq.execute_at ASC LIMIT ?", (min(limit, 500),)).fetchall()
        return _ok([row_to_dict(r) for r in rows])
    finally:
        conn.close()


@mcp.tool(name="schedule_cancel", description="Cancel a pending scheduled action")
def schedule_cancel(schedule_id: int) -> dict:
    conn = get_db()
    try:
        entry = conn.execute("SELECT * FROM schedule_queue WHERE id = ?", (schedule_id,)).fetchone()
        if not entry:
            return _err("Schedule entry not found", 404)
        if entry["status"] != "pending":
            return _err(f"Cannot cancel entry with status '{entry['status']}'", 400)
        conn.execute("UPDATE schedule_queue SET status = 'done', updated_at = ? WHERE id = ?", (_now(), schedule_id))
        conn.commit()
        return _ok(None, f"Schedule #{schedule_id} cancelled")
    finally:
        conn.close()


# ── Analytics ─────────────────────────────────────────────────────────────────

@mcp.tool(name="analytics_overview", description="Get high-level blog analytics")
def analytics_overview() -> dict:
    conn = get_db()
    try:
        status_counts = conn.execute("SELECT status, COUNT(*) as count FROM posts GROUP BY status").fetchall()
        status_data = {r["status"]: r["count"] for r in status_counts}
        total_categories = conn.execute("SELECT COUNT(*) as c FROM categories").fetchone()["c"]
        pending_schedule = conn.execute("SELECT COUNT(*) as c FROM schedule_queue WHERE status = 'pending'").fetchone()["c"]
        return _ok({
            "total_posts": sum(status_data.values()),
            "by_status": status_data,
            "total_categories": total_categories,
            "pending_schedule_items": pending_schedule,
        })
    finally:
        conn.close()


@mcp.tool(name="analytics_by_category", description="Post counts grouped by category")
def analytics_by_category() -> dict:
    conn = get_db()
    try:
        rows = conn.execute("SELECT c.id, c.name, c.slug, COUNT(p.id) as post_count FROM categories c LEFT JOIN posts p ON p.category_id = c.id AND p.status = 'published' GROUP BY c.id ORDER BY post_count DESC").fetchall()
        return _ok([row_to_dict(r) for r in rows])
    finally:
        conn.close()


@mcp.tool(name="analytics_by_day", description="Posts published per day, last N days")
def analytics_by_day(days: int = 30) -> dict:
    conn = get_db()
    try:
        rows = conn.execute("SELECT DATE(published_at) as day, COUNT(*) as count FROM posts WHERE status = 'published' AND published_at >= datetime('now', ?) GROUP BY DATE(published_at) ORDER BY day ASC", (f"-{min(days, 365)} days",)).fetchall()
        return _ok([row_to_dict(r) for r in rows])
    finally:
        conn.close()


@mcp.tool(name="analytics_tag_cloud", description="Tag frequency across all published posts")
def analytics_tag_cloud() -> dict:
    conn = get_db()
    try:
        rows = conn.execute("SELECT tags FROM posts WHERE status = 'published' AND tags != '[]'").fetchall()
        from collections import Counter
        tag_counts = Counter()
        for r in rows:
            tags = json.loads(r["tags"] or "[]")
            for t in tags:
                tag_counts[t.lower().strip()] += 1
        return _ok([{"tag": tag, "count": count} for tag, count in tag_counts.most_common(100)])
    finally:
        conn.close()


# ── Settings / Domain ─────────────────────────────────────────────────────────

@mcp.tool(name="settings_get", description="Get blog settings")
def settings_get() -> dict:
    """Get current blog settings (title, description, custom domain, etc.)."""
    conn = get_db()
    try:
        from collections import OrderedDict
        # Store settings in a simple settings table or just in a single row
        # For standalone, we store settings as a single-row table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS blog_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                blog_title TEXT NOT NULL DEFAULT 'My Blog',
                blog_description TEXT DEFAULT '',
                custom_domain TEXT,
                domain_verified INTEGER DEFAULT 0,
                domain_verification_token TEXT,
                timezone TEXT DEFAULT 'UTC',
                posts_per_page INTEGER DEFAULT 10,
                enable_comments INTEGER DEFAULT 0
            )
        """)
        conn.execute("INSERT OR IGNORE INTO blog_settings (id) VALUES (1)")
        conn.commit()
        row = conn.execute("SELECT * FROM blog_settings WHERE id = 1").fetchone()
        d = dict(row) if row else {}
        if "domain_verified" in d:
            d["domain_verified"] = bool(d["domain_verified"])
        if "enable_comments" in d:
            d["enable_comments"] = bool(d["enable_comments"])
        return _ok(d)
    finally:
        conn.close()


@mcp.tool(name="settings_update", description="Update blog settings")
def settings_update(
    blog_title: str | None = None,
    blog_description: str | None = None,
    custom_domain: str | None = None,
    timezone: str | None = None,
    posts_per_page: int | None = None,
    enable_comments: bool | None = None,
) -> dict:
    """Update blog settings including custom domain."""
    conn = get_db()
    try:
        # Ensure row exists
        conn.execute("CREATE TABLE IF NOT EXISTS blog_settings (id INTEGER PRIMARY KEY CHECK (id = 1), blog_title TEXT NOT NULL DEFAULT 'My Blog', blog_description TEXT DEFAULT '', custom_domain TEXT, domain_verified INTEGER DEFAULT 0, domain_verification_token TEXT, timezone TEXT DEFAULT 'UTC', posts_per_page INTEGER DEFAULT 10, enable_comments INTEGER DEFAULT 0)")
        conn.execute("INSERT OR IGNORE INTO blog_settings (id) VALUES (1)")

        fields, values = [], []
        if blog_title is not None:
            fields.append("blog_title = ?"); values.append(blog_title)
        if blog_description is not None:
            fields.append("blog_description = ?"); values.append(blog_description)
        if custom_domain is not None:
            import secrets
            fields.append("custom_domain = ?"); values.append(custom_domain)
            fields.append("domain_verified = 0")
            fields.append("domain_verification_token = ?"); values.append(secrets.token_hex(32))
        if timezone is not None:
            fields.append("timezone = ?"); values.append(timezone)
        if posts_per_page is not None:
            fields.append("posts_per_page = ?"); values.append(posts_per_page)
        if enable_comments is not None:
            fields.append("enable_comments = ?"); values.append(int(enable_comments))

        if fields:
            values.append(1)
            conn.execute(f"UPDATE blog_settings SET {', '.join(fields)} WHERE id = ?", values)
            conn.commit()

        row = conn.execute("SELECT * FROM blog_settings WHERE id = 1").fetchone()
        d = dict(row) if row else {}
        if "domain_verified" in d: d["domain_verified"] = bool(d["domain_verified"])
        if "enable_comments" in d: d["enable_comments"] = bool(d["enable_comments"])
        return _ok(d, "Settings updated")
    finally:
        conn.close()


@mcp.tool(name="settings_get_domain_record", description="Get DNS TXT record for domain verification")
def settings_get_domain_record() -> dict:
    """Get the verification record needed to prove domain ownership."""
    conn = get_db()
    try:
        row = conn.execute("SELECT custom_domain, domain_verified, domain_verification_token FROM blog_settings WHERE id = 1").fetchone()
        if not row or not row["custom_domain"]:
            return _err("No custom domain configured. Set one first.", 400)
        token = row["domain_verification_token"] or "set-a-domain-first"
        return _ok({
            "domain": row["custom_domain"],
            "verified": bool(row["domain_verified"]),
            "verification_token": token,
            "dns_record": f"blogai-verify={token}",
            "instructions": f"Add a TXT record for _blogai-verify.{row['custom_domain']} with value: {token}",
        })
    finally:
        conn.close()


# ── Main ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    mcp.run()
