"""
BlogAI CLI — manage your blog from the command line.

Usage:
    blogai posts list
    blogai posts create "My Post" --slug my-post --content "# Hello"
    blogai posts publish <post-id>
    blogai schedule add <post-id> "2026-06-01T10:00:00"
    blogai agents list
    blogai serve          # Start local API + MCP + scheduler
"""

import json
import os
import sys
from datetime import datetime

import click

from blogai_agent import BlogClient


def _client() -> BlogClient:
    return BlogClient()


# ── Posts ────────────────────────────────────────────────────────────────────


@click.group()
def posts():
    """Manage blog posts."""
    pass


@posts.command("list")
@click.option("--page", "-p", default=1, type=int, help="Page number")
@click.option("--page-size", "-s", default=20, type=int, help="Items per page")
@click.option("--status", type=click.Choice(["draft", "published", "archived"]))
@click.option("--search", help="Search in title/content")
def list_posts(page, page_size, status, search):
    """List all blog posts."""
    result = _client().list_posts(page=page, page_size=page_size, status=status, search=search)
    items = result.get("items", [])
    if not items:
        click.echo("No posts found.")
        return

    click.echo(f"\n{'ID':<36} {'TITLE':<40} {'STATUS':<12} {'DATE':<20}")
    click.echo("-" * 108)
    for p in items:
        created = p.get("created_at", "")[:19]
        click.echo(f"{p['id']:<36} {p['title'][:38]:<40} {p['status']:<12} {created:<20}")
    click.echo(f"\nPage {result.get('page')} of {max(1, (result.get('total', 0) - 1) // page_size + 1)} ({result.get('total')} total)")


@posts.command("get")
@click.argument("post_id")
def get_post(post_id):
    """Get a single post."""
    result = _client().get_post(post_id)
    click.echo(json.dumps(result, indent=2, default=str))


@posts.command("create")
@click.argument("title")
@click.option("--slug", "-s", required=True, help="URL slug")
@click.option("--content", "-c", required=True, help="Markdown content (or path to file with @file.md)")
@click.option("--excerpt", "-e", help="Short excerpt")
@click.option("--status", type=click.Choice(["draft", "published"]), default="draft")
@click.option("--tags", "-t", multiple=True, help="Tags (repeatable)")
@click.option("--category-id", help="Category ID")
def create_post(title, slug, content, excerpt, status, tags, category_id):
    """Create a new blog post."""
    # Support loading content from file
    if content.startswith("@"):
        filepath = content[1:]
        if os.path.isfile(filepath):
            with open(filepath) as f:
                content = f.read()
            click.echo(f"Loaded content from {filepath}")
        else:
            click.echo(f"File not found: {filepath}", err=True)
            sys.exit(1)

    result = _client().create_post(
        title=title,
        slug=slug,
        content=content,
        excerpt=excerpt,
        status=status,
        tags=list(tags) if tags else None,
        category_id=category_id,
    )
    click.echo(f"✅ Post created: {result['id']}")
    click.echo(f"   Title: {result['title']}")
    click.echo(f"   Slug:  {result['slug']}")
    click.echo(f"   Status: {result['status']}")


@posts.command("update")
@click.argument("post_id")
@click.option("--title", help="New title")
@click.option("--slug", help="New slug")
@click.option("--content", help="New markdown content")
@click.option("--excerpt", help="New excerpt")
@click.option("--status", type=click.Choice(["draft", "published", "archived"]))
@click.option("--tags", multiple=True, help="Tags (repeatable)")
def update_post(post_id, **kwargs):
    """Update an existing post."""
    data = {k: v for k, v in kwargs.items() if v is not None}
    if data.get("tags"):
        data["tags"] = list(data["tags"])
    result = _client().update_post(post_id, **data)
    click.echo(f"✅ Post updated: {result['title']}")


@posts.command("publish")
@click.argument("post_id")
def publish_post(post_id):
    """Publish a draft post."""
    result = _client().publish_post(post_id)
    click.echo(f"✅ Post published: {result['title']}")


@posts.command("delete")
@click.argument("post_id")
@click.confirmation_option(prompt="Delete this post permanently?")
def delete_post(post_id):
    """Delete a post permanently."""
    result = _client().delete_post(post_id)
    click.echo(f"✅ {result.get('detail', 'Deleted')}")


# ── Categories ───────────────────────────────────────────────────────────────


@click.group()
def categories():
    """Manage categories."""
    pass


@categories.command("list")
def list_categories():
    """List all categories."""
    cats = _client().list_categories()
    if not cats:
        click.echo("No categories found.")
        return
    click.echo(f"\n{'ID':<36} {'NAME':<30} {'SLUG':<30} {'POSTS'}")
    click.echo("-" * 100)
    for c in cats:
        click.echo(f"{c['id']:<36} {c['name']:<30} {c['slug']:<30}")


@categories.command("create")
@click.argument("name")
@click.argument("slug")
@click.option("--description", "-d", help="Description")
@click.option("--color", help="Hex color e.g. #ff6600")
def create_category(name, slug, description, color):
    """Create a new category."""
    result = _client().create_category(name=name, slug=slug, description=description, color=color)
    click.echo(f"✅ Category created: {result['name']} ({result['id']})")


# ── Schedule ─────────────────────────────────────────────────────────────────


@click.group()
def schedule():
    """Manage scheduled publications."""
    pass


@schedule.command("add")
@click.argument("post_id")
@click.argument("scheduled_at")
@click.option("--recurrency", type=click.Choice(["daily", "weekly", "monthly"]), help="Recurrency pattern")
def add_schedule(post_id, scheduled_at, recurrency):
    """Schedule a post for publication.

    SCHEDULED_AT: ISO 8601 datetime (e.g. "2026-06-01T10:00:00")
    """
    result = _client().schedule_post(post_id=post_id, scheduled_at=scheduled_at, recurrency=recurrency)
    click.echo(f"✅ Post scheduled for {result['scheduled_at']}")
    click.echo(f"   Schedule ID: {result['id']}")


@schedule.command("list")
@click.option("--status", type=click.Choice(["pending", "published", "failed", "cancelled"]))
def list_schedules(status):
    """List scheduled publications."""
    scheds = _client().list_schedules(status=status)
    if not scheds:
        click.echo("No schedules found.")
        return
    click.echo(f"\n{'ID':<36} {'POST ID':<36} {'SCHEDULED':<22} {'STATUS':<12}")
    click.echo("-" * 106)
    for s in scheds:
        click.echo(f"{s['id']:<36} {s['post_id'][:34]:<36} {str(s.get('scheduled_at', ''))[:19]:<22} {s['status']:<12}")


@schedule.command("cancel")
@click.argument("schedule_id")
def cancel_schedule(schedule_id):
    """Cancel a scheduled publication."""
    result = _client().cancel_schedule(schedule_id)
    click.echo(f"✅ Schedule cancelled")


# ── Agents ───────────────────────────────────────────────────────────────────


@click.group()
def agents():
    """Manage AI agents."""
    pass


@agents.command("list")
@click.option("--type", "agent_type", type=click.Choice(["content", "editor", "researcher"]))
def list_agents(agent_type):
    """List configured AI agents."""
    items = _client().list_agents(agent_type=agent_type)
    if not items:
        click.echo("No agents configured.")
        return
    click.echo(f"\n{'ID':<36} {'NAME':<30} {'TYPE':<12} {'PROVIDER':<12} {'MODEL':<20} {'ACTIVE'}")
    click.echo("-" * 120)
    for a in items:
        click.echo(f"{a['id']:<36} {a['name']:<30} {a.get('agent_type', '?'):<12} {a.get('provider', '?'):<12} {str(a.get('model', ''))[:18]:<20} {'✅' if a.get('is_active') else '❌'}")


@agents.command("register")
@click.argument("name")
@click.option("--type", "agent_type", type=click.Choice(["content", "editor", "researcher"]), default="content")
@click.option("--provider", type=click.Choice(["openai", "anthropic", "local"]), default="openai")
@click.option("--model", help="Model name")
@click.option("--prompt", help="System prompt")
@click.option("--temperature", type=float, default=0.7)
@click.option("--max-tokens", type=int, default=2048)
def register_agent(name, agent_type, provider, model, prompt, temperature, max_tokens):
    """Register a new AI agent."""
    result = _client().register_agent(
        name=name,
        agent_type=agent_type,
        provider=provider,
        model=model,
        system_prompt=prompt,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    click.echo(f"✅ Agent registered: {result['name']} ({result['id']})")


# ── Server ───────────────────────────────────────────────────────────────────


@click.command()
@click.option("--host", default="0.0.0.0", help="Host to bind")
@click.option("--port", default=8000, type=int, help="Port")
def serve(host, port):
    """Start the BlogAI API server."""
    click.echo(f"🚀 Starting BlogAI API on http://{host}:{port}")
    click.echo(f"   Docs at http://{host}:{port}/docs")
    os.execvp("uvicorn", ["uvicorn", "app.main:app", "--host", host, "--port", str(port), "--reload"])


# ── Root CLI ─────────────────────────────────────────────────────────────────


@click.group()
def cli():
    """BlogAI — AI-powered blog management from the command line."""
    pass


cli.add_command(posts)
cli.add_command(categories)
cli.add_command(schedule)
cli.add_command(agents)
cli.add_command(serve)

if __name__ == "__main__":
    cli()
