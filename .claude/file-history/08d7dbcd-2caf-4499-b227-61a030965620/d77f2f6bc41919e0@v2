#!/bin/bash
# JyotishAI local development - starts backend + frontend
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Install frontend deps
cd "$PROJECT_DIR/frontend" && npm install --silent
echo "Frontend deps installed"

# Start backend
cd "$PROJECT_DIR/backend"
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
echo "Backend started on port 8000"

# Wait for backend to start
sleep 3

# Start frontend
cd "$PROJECT_DIR/frontend"
npm run dev &
FRONTEND_PID=$!
echo "Frontend started on port 5000"

wait $FRONTEND_PID $BACKEND_PID
