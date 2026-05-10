.PHONY: install install-all install-backend install-frontend dev dev-backend dev-frontend build build-frontend seed serve scheduler lint clean

# ── Install ──────────────────────────────────────────────────────────────────

install-all: install-backend install-sdk install-cli install-frontend install-mcp

install:
	pip install -e sdk/
	pip install -e cli/

install-backend:
	cd backend && pip install -r requirements.txt

install-sdk:
	cd sdk && pip install -e .

install-cli:
	cd cli && pip install -e .

install-mcp:
	cd mcp && pip install -r requirements.txt

install-frontend:
	cd frontend && npm install

# ── Development ──────────────────────────────────────────────────────────────

dev: dev-backend

dev-backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd frontend && npm run dev

seed:
	python scripts/seed_demo.py

serve:
	cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000

scheduler:
	python scripts/scheduler_daemon.py --daemon

# ── Build ────────────────────────────────────────────────────────────────────

build-frontend:
	cd frontend && npm run build

# ── Lint ─────────────────────────────────────────────────────────────────────

lint:
	ruff check sdk/ cli/ mcp/ backend/app/ scripts/

# ── Clean ────────────────────────────────────────────────────────────────────

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".next" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .blogai/
	find . -name "*.db" -delete
	find . -name "*.db-wal" -delete
	find . -name "*.db-shm" -delete

# ── Docker ───────────────────────────────────────────────────────────────────

docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-build:
	docker compose build
