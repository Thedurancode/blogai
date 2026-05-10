"""
BlogAI Demo Seed Script — populates the database with sample data.

Usage:
    python scripts/seed_demo.py
"""

import os
import sys
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sdk"))
from blogai_agent import BlogClient

POSTS = [
    {
        "title": "Getting Started with AI-Powered Blogging",
        "slug": "getting-started-ai-blogging",
        "content": """# Getting Started with AI-Powered Blogging

Blogging has evolved. With AI agents, you can automate content creation, scheduling, and publishing.

## Why AI Blogging?

- **Consistency**: Never miss a publish date
- **Scale**: Generate multiple posts per day
- **Quality**: AI-assisted editing and optimization
- **Analytics**: Data-driven content decisions

## Getting Started

1. **Set up your blog** — Deploy BlogAI with `docker-compose up`
2. **Register an agent** — `blogai agents register my-writer`
3. **Create your first post** — `blogai posts create "Hello World" --slug hello --content "# Hello"`
4. **Schedule it** — `blogai schedule add <post-id> "2026-06-01T10:00:00"`
5. **Let the daemon do the rest** — Runs on cron, publishes automatically

> "The best blog is the one you actually publish." — Every content creator
""",
        "excerpt": "Learn how to set up an AI-powered blog that publishes itself with intelligent agents.",
        "status": "published",
        "tags": ["ai", "blogging", "getting-started"],
    },
    {
        "title": "Understanding the Model Context Protocol (MCP)",
        "slug": "understanding-mcp",
        "content": """# Understanding the Model Context Protocol

The Model Context Protocol (MCP) is an open standard that allows AI models to interact with external tools and data sources.

## What is MCP?

MCP provides a standardized way for AI assistants to:
- **Read data** from databases and APIs
- **Write data** to external systems
- **Execute actions** like publishing posts
- **Query information** across platforms

## How BlogAI Uses MCP

BlogAI implements a full MCP server that exposes all blog operations as tools:

```python
# An AI agent can do this:
- blog_create_post    → Write new content
- blog_publish_post   → Go live immediately
- blog_schedule_post  → Queue for later
- blog_get_analytics  → Check performance
```

## Why This Matters

MCP turns your blog from a static website into a **collaborative publishing platform** where AI agents work alongside humans.
""",
        "excerpt": "MCP is the protocol that lets AI agents manage your blog. Here's how BlogAI uses it.",
        "status": "published",
        "tags": ["mcp", "protocol", "ai-agents"],
    },
    {
        "title": "Building a Scheduler Daemon for Automated Publishing",
        "slug": "scheduler-daemon-automation",
        "content": """# Building a Scheduler Daemon

One of the most powerful features of BlogAI is the scheduler daemon — a lightweight script that runs on cron and handles all automated publishing.

## How It Works

```
┌──────────┐     ┌──────────────┐     ┌───────────┐
│  Agent   │────→│  Schedule DB │────→│  Daemon   │
│  Creates │     │  (SQLite)    │     │  (cron)   │
│  Post    │     │              │     │           │
└──────────┘     │  pending     │     │ checks    │
                 │  due at 10AM │     │ every 5m  │
                 └──────────────┘     │ publishes │
                                      └───────────┘
```

## Features

- **Recurring schedules** — Daily, weekly, monthly
- **Error handling** — Failed publishes are logged
- **Dry run mode** — Test without publishing
- **Daemon mode** — Continuous loop for real-time publishing

## Running It

```bash
# One-off check (cron-friendly)
python scripts/scheduler_daemon.py

# Continuous daemon
python scripts/scheduler_daemon.py --daemon

# Cron entry (every 5 minutes)
*/5 * * * * cd /path/to/blogai && python scripts/scheduler_daemon.py
```

The daemon is the heartbeat of your autonomous blog.
""",
        "excerpt": "A deep dive into BlogAI's scheduler daemon — the engine that powers autonomous publishing.",
        "status": "published",
        "tags": ["scheduler", "automation", "daemon"],
    },
    {
        "title": "AI Agents as Blog Editors: A Practical Guide",
        "slug": "ai-agents-blog-editors",
        "content": """# AI Agents as Blog Editors

AI agents aren't just for writing — they can handle the entire editorial workflow.

## Agent Roles

### Content Writer
Creates drafts from briefs, topics, or research notes.

### Editor
Reviews drafts, suggests improvements, checks SEO.

### Researcher
Gathers data, finds sources, compiles statistics.

## Example Workflow

1. **Researcher Agent** gathers data → outputs structured research
2. **Content Agent** writes a draft → posts as draft
3. **Editor Agent** reviews → suggests changes
4. **Scheduler** queues it for optimal time
5. **Daemon** publishes automatically

## Registering Agents

```bash
blogai agents register researcher-1 --type researcher --model gpt-4o
blogai agents register writer-1 --type content --model claude-sonnet-4
blogai agents register editor-1 --type editor --model gpt-4o
```

Each agent has its own system prompt, temperature, and model configuration.
""",
        "excerpt": "How to set up a complete AI editorial team with BlogAI's agent system.",
        "status": "published",
        "tags": ["ai-agents", "editorial", "workflow"],
    },
    {
        "title": "Mobile-First Blog Design: Best Practices",
        "slug": "mobile-first-blog-design",
        "content": """# Mobile-First Blog Design

BlogAI's frontend is built mobile-first. Here's why that matters.

## Why Mobile First?

- **60%+** of blog traffic comes from mobile devices
- **Google** uses mobile-first indexing
- **Faster** load times for all users
- **Better** user engagement and retention

## Design Principles

### 1. Responsive Typography
Text scales perfectly from 320px phones to 4K monitors.

### 2. Touch-Friendly Navigation
Thumb-friendly tap targets, swipe gestures, bottom nav.

### 3. Progressive Enhancement
Start with the mobile experience, enhance for desktop.

### 4. Dark Mode
Built-in with system preference detection.

## Tech Stack

- **Next.js 14** with App Router
- **Tailwind CSS** with shadcn design system
- **CSS Variables** for theming
- **Lucide Icons** for consistent iconography

BlogAI proves that developer blogs can be both beautiful and fast on any device.
""",
        "excerpt": "BlogAI's frontend is built mobile-first from the ground up. Here are the design principles.",
        "status": "published",
        "tags": ["mobile-first", "design", "frontend"],
    },
    {
        "title": "The Future of Autonomous Content Publishing",
        "slug": "future-autonomous-content-publishing",
        "content": """# The Future of Autonomous Content Publishing

We're entering an era where content publishing can be fully autonomous — from ideation to distribution.

## Today: Manual → Assisted

Most blogs still follow the manual workflow:
1. Writer thinks of an idea
2. Writes the post
3. Publishes it
4. Hopes people read it

## Tomorrow: Autonomous → Strategic

With BlogAI, the workflow becomes:
1. Agents monitor trends and suggest topics
2. Researcher gathers data automatically
3. AI writes and optimizes
4. Scheduler publishes at peak times
5. Analytics drive content strategy

## The Human Role

Humans don't disappear — they become **editors and strategists**, focusing on:
- Content direction
- Brand voice
- Quality control
- Community engagement

> "Let AI handle the publishing. You handle the vision."

BlogAI is built for this future.
""",
        "excerpt": "The vision for autonomous content publishing — where AI agents handle the workflow while humans focus on strategy.",
        "status": "draft",
        "tags": ["future", "autonomous", "vision"],
    },
]

CATEGORIES = [
    {"name": "Technology", "slug": "technology", "description": "Tech tutorials and guides", "color": "#3b82f6"},
    {"name": "AI & ML", "slug": "ai-ml", "description": "Artificial intelligence and machine learning", "color": "#8b5cf6"},
    {"name": "Productivity", "slug": "productivity", "description": "Tools and workflows", "color": "#10b981"},
    {"name": "Design", "slug": "design", "description": "UI/UX and design patterns", "color": "#f59e0b"},
]

AGENTS = [
    {
        "name": "content-writer-pro",
        "agent_type": "content",
        "provider": "openai",
        "model": "gpt-4o",
        "system_prompt": "You are a professional blog writer. Write engaging, well-researched articles with clear structure and actionable insights.",
        "temperature": 0.7,
        "max_tokens": 4096,
    },
    {
        "name": "editor-reviewer",
        "agent_type": "editor",
        "provider": "anthropic",
        "model": "claude-sonnet-4",
        "system_prompt": "You are a senior blog editor. Review drafts for clarity, accuracy, SEO optimization, and brand voice consistency. Provide specific, actionable feedback.",
        "temperature": 0.4,
        "max_tokens": 2048,
    },
    {
        "name": "research-assistant",
        "agent_type": "researcher",
        "provider": "openai",
        "model": "gpt-4o-mini",
        "system_prompt": "You are a research assistant. Gather data, statistics, and sources for blog posts. Always cite your sources.",
        "temperature": 0.3,
        "max_tokens": 2048,
    },
]


def seed():
    client = BlogClient()

    print("🌱 BlogAI Demo Seed\n")

    # Verify connection
    health = client.health_check()
    print(f"✅ Connected: {json.dumps(health)}\n")

    # Seed categories
    print("📁 Creating categories...")
    cat_ids = {}
    for cat in CATEGORIES:
        try:
            result = client.create_category(**cat)
            cat_ids[cat["slug"]] = result["id"]
            print(f"  ✅ {cat['name']}")
        except Exception as e:
            print(f"  ⚠️  {cat['name']}: {e}")

    # Seed posts
    print("\n📝 Creating posts...")
    post_ids = []
    for i, post in enumerate(POSTS):
        try:
            # Assign category
            if i < 2:
                post["category_id"] = cat_ids.get("technology")
            elif i < 4:
                post["category_id"] = cat_ids.get("ai-ml")
            elif i < 5:
                post["category_id"] = cat_ids.get("design")
            else:
                post["category_id"] = cat_ids.get("productivity")

            result = client.create_post(**post)
            post_ids.append(result["id"])
            print(f"  ✅ {post['title']} [{post['status']}]")
        except Exception as e:
            print(f"  ⚠️  {post['title']}: {e}")

    # Seed agents
    print("\n🤖 Registering agents...")
    for agent in AGENTS:
        try:
            result = client.register_agent(**agent)
            print(f"  ✅ {agent['name']} ({agent['agent_type']})")
        except Exception as e:
            print(f"  ⚠️  {agent['name']}: {e}")

    # Schedule a future post
    print("\n📅 Scheduling a future post...")
    if post_ids:
        try:
            from datetime import datetime, timedelta, timezone
            tomorrow = datetime.now(timezone.utc) + timedelta(hours=24)
            client.schedule_post(post_ids[-1], tomorrow.isoformat())
            print(f"  ✅ Scheduled draft '{POSTS[-1]['title']}' for {tomorrow.strftime('%Y-%m-%d %H:%M UTC')}")
        except Exception as e:
            print(f"  ⚠️  Schedule: {e}")

    print("\n✨ Seed complete!")
    print(f"   Categories: {len(CATEGORIES)}")
    print(f"   Posts: {len(POSTS)}")
    print(f"   Agents: {len(AGENTS)}")
    print(f"\n   Run 'blogai posts list' to see your content.")


if __name__ == "__main__":
    seed()
