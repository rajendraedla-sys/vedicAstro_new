# JyotishAI Makefile
# Local development commands (no Docker)

.PHONY: help setup start stop status test db-shell db-create backend frontend install

# Default target
help:
	@echo "JyotishAI Local Development Commands"
	@echo "====================================="
	@echo ""
	@echo "Setup:"
	@echo "  make setup        - Install all local services (requires sudo)"
	@echo "  make install      - Install Python + Node dependencies"
	@echo "  make db-create    - Create database and user"
	@echo ""
	@echo "Running:"
	@echo "  make start        - Start all services (postgres, redis, qdrant)"
	@echo "  make stop         - Stop all services"
	@echo "  make status       - Check service status"
	@echo "  make backend      - Run backend dev server (port 8000)"
	@echo "  make frontend     - Run frontend dev server (port 5000)"
	@echo "  make dev          - Run backend + frontend together"
	@echo ""
	@echo "Database:"
	@echo "  make db-shell     - PostgreSQL shell"
	@echo "  make db-backup    - Backup database"
	@echo "  make db-reset     - Drop and recreate database"
	@echo ""
	@echo "Testing:"
	@echo "  make test         - Run all tests"
	@echo "  make test-phase1  - Run phase 1 tests"
	@echo "  make test-e2e     - Run E2E tests"

# Setup: install system services
setup:
	sudo bash setup-local.sh

# Install app dependencies
install:
	pip install -r requirements.txt
	cd frontend && npm install

# Start local services
start:
	@echo "Starting services..."
	sudo systemctl start postgresql
	sudo systemctl start redis-server
	@if [ -f "$$HOME/.local/bin/qdrant" ]; then \
		echo "Starting Qdrant..."; \
		cd $$HOME/.local/share/qdrant && $$HOME/.local/bin/qdrant --config-path $$HOME/.local/share/qdrant/config.yaml > /tmp/qdrant.log 2>&1 & \
		echo "Qdrant PID: $$!"; \
	else \
		echo "Qdrant not installed. Run 'make setup' first."; \
	fi
	@echo "Services started."

# Stop local services
stop:
	@echo "Stopping services..."
	sudo systemctl stop postgresql
	sudo systemctl stop redis-server
	@pkill -f "qdrant --storage-path" 2>/dev/null || true
	@echo "Services stopped."

# Check service status
status:
	@echo "=== PostgreSQL ==="
	@pg_isready -h localhost 2>/dev/null && echo "  Running" || echo "  Not running"
	@echo "=== Redis ==="
	@redis-cli ping 2>/dev/null && echo "  Running" || echo "  Not running"
	@echo "=== Qdrant ==="
	@curl -sf http://localhost:6333/healthz >/dev/null 2>&1 && echo "  Running" || echo "  Not running"

# Run backend
backend:
	cd backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Run frontend
frontend:
	cd frontend && npm run dev

# Run both backend and frontend
dev:
	bash start.sh

# Database management
db-shell:
	psql -h localhost -U jyotishai -d jyotishai

db-create:
	sudo -u postgres psql -c "CREATE USER jyotishai WITH PASSWORD 'jyotishai_local_dev';" 2>/dev/null || true
	sudo -u postgres psql -c "CREATE DATABASE jyotishai OWNER jyotishai;" 2>/dev/null || true
	sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE jyotishai TO jyotishai;"

db-backup:
	@mkdir -p backups
	pg_dump -h localhost -U jyotishai jyotishai > backups/jyotishai_$$(date +%Y%m%d_%H%M%S).sql
	@echo "Database backup created in backups/"

db-reset:
	@echo "WARNING: This will drop and recreate the jyotishai database!"
	@read -p "Continue? [y/N] " confirm && [ "$$confirm" = "y" ] || exit 1
	sudo -u postgres psql -c "DROP DATABASE IF EXISTS jyotishai;"
	sudo -u postgres psql -c "CREATE DATABASE jyotishai OWNER jyotishai;"
	@echo "Database reset complete."

# Testing
test:
	cd backend && pytest ../tests/ -v

test-phase1:
	cd backend && pytest ../tests/test_phase1.py -v

test-e2e:
	cd backend && pytest ../tests/test_intelligent_horoscope_e2e.py -v
