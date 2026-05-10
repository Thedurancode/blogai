"""
BlogAI Scheduler Daemon — runs on cron, processes schedule_queue.

This script checks for pending scheduled posts whose time has come,
publishes them, and logs the results. Recurring schedules are auto-renewed.

Usage:
    # Run once (cron-friendly: */5 * * * * python scripts/scheduler_daemon.py)
    python scripts/scheduler_daemon.py

    # Run as a continuous daemon
    python scripts/scheduler_daemon.py --daemon
"""

import os
import sys
import time
import json
from datetime import datetime, timezone

# Add the SDK to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sdk"))
from blogai_agent import BlogClient


def process_schedules(client: BlogClient, dry_run: bool = False) -> list[dict]:
    """Check and publish any overdue scheduled posts."""
    results = []

    # Get all pending schedules
    schedules = client.list_schedules(status="pending")

    now = datetime.now(timezone.utc)
    due = []

    for s in schedules:
        sched_at_str = s.get("scheduled_at", "")
        try:
            # Parse ISO 8601
            if sched_at_str.endswith("Z"):
                sched_at_str = sched_at_str[:-1] + "+00:00"
            sched_at = datetime.fromisoformat(sched_at_str)
            # Make naive datetimes timezone-aware (assume UTC)
            if sched_at.tzinfo is None:
                sched_at = sched_at.replace(tzinfo=timezone.utc)
            if sched_at <= now:
                due.append(s)
        except (ValueError, TypeError) as e:
            print(f"  ⚠️  Could not parse schedule {s['id']}: {sched_at_str} — {e}")
            continue

    if not due:
        print(f"  ✓ No due schedules (checked {len(schedules)} pending)")
        return results

    print(f"  📋 Found {len(due)} due schedule(s) to process")

    for s in due:
        schedule_id = s["id"]
        post_id = s["post_id"]
        recurrency = s.get("recurrency")

        print(f"  → Publishing post {post_id} (schedule: {schedule_id})...")

        if dry_run:
            print(f"     [DRY RUN] Would publish post {post_id}")
            results.append({"schedule_id": schedule_id, "post_id": post_id, "status": "dry-run"})
            continue

        try:
            # Publish the post
            post = client.publish_post(post_id)
            print(f"     ✅ Published: {post.get('title', post_id)}")
            results.append({"schedule_id": schedule_id, "post_id": post_id, "status": "published", "title": post.get("title")})

            # Handle recurrency
            if recurrency:
                import calendar
                sched_at = datetime.fromisoformat(s["scheduled_at"].replace("Z", "+00:00"))
                if recurrency == "daily":
                    next_time = sched_at.replace(day=sched_at.day + 1)
                elif recurrency == "weekly":
                    next_time = sched_at.replace(day=sched_at.day + 7)
                elif recurrency == "monthly":
                    month = sched_at.month + 1
                    year = sched_at.year + (month - 1) // 12
                    month = ((month - 1) % 12) + 1
                    last_day = calendar.monthrange(year, month)[1]
                    day = min(sched_at.day, last_day)
                    next_time = sched_at.replace(year=year, month=month, day=day)
                else:
                    next_time = None

                if next_time:
                    # Create new recurring schedule with new post content
                    new_post = client.create_post(
                        title=post.get("title", "Recurring Post"),
                        slug=f"{post.get('slug', 'recurring')}-{next_time.strftime('%Y%m%d')}",
                        content=post.get("content", ""),
                        status="draft",
                    )
                    client.schedule_post(new_post["id"], next_time.isoformat(), recurrency)
                    print(f"     🔄 Recurring ({recurrency}): next at {next_time.isoformat()}")
                else:
                    print(f"     ⚠️  Unknown recurrency: {recurrency}")
            else:
                # One-off: mark as published (API handles this via status change)
                print(f"     ✓ One-off schedule completed")

        except Exception as e:
            print(f"     ❌ Failed: {e}")
            results.append({"schedule_id": schedule_id, "post_id": post_id, "status": "failed", "error": str(e)})

    return results


def daemon_loop(client: BlogClient, interval: int = 60):
    """Run the scheduler continuously."""
    print(f"\n🔁 BlogAI Scheduler Daemon running (check every {interval}s)")
    print(f"   Press Ctrl+C to stop\n")

    try:
        while True:
            now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{now}] Checking schedules...")
            results = process_schedules(client)
            if results:
                print(f"\n  📊 Processed {len(results)} schedule(s)")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n\n🛑 Scheduler stopped.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="BlogAI Scheduler Daemon")
    parser.add_argument("--daemon", action="store_true", help="Run continuously instead of once")
    parser.add_argument("--interval", type=int, default=60, help="Check interval in seconds (daemon mode)")
    parser.add_argument("--dry-run", action="store_true", help="Check without publishing")
    parser.add_argument("--api-url", help="BlogAI API URL (default: http://localhost:8000)")
    parser.add_argument("--api-key", help="BlogAI API key")

    args = parser.parse_args()

    client = BlogClient(
        base_url=args.api_url or os.getenv("BLOGAI_API_URL", "http://localhost:8000"),
        api_key=args.api_key or os.getenv("BLOGAI_API_KEY", "blogai-dev-key-2026"),
    )

    # Verify connection
    try:
        health = client.health_check()
        print(f"✅ Connected to BlogAI API: {health}")
    except Exception as e:
        print(f"❌ Cannot connect to BlogAI API: {e}")
        print(f"   Make sure the backend is running at {client.base_url}")
        sys.exit(1)

    if args.daemon:
        daemon_loop(client, interval=args.interval)
    else:
        process_schedules(client, dry_run=args.dry_run)
