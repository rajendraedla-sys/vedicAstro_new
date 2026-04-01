#!/bin/bash
cd /home/runner/workspace/frontend && npm install --silent &
FRONTEND_INSTALL=$!
wait $FRONTEND_INSTALL
echo "Frontend deps installed"

# Start backend
cd /home/runner/workspace/backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
echo "Backend started on port 8000"

# Wait for backend to start
sleep 3

# Start frontend
cd /home/runner/workspace/frontend
npm run dev &
FRONTEND_PID=$!
echo "Frontend started on port 5000"

wait $FRONTEND_PID $BACKEND_PID
