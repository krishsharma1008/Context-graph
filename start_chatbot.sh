#!/bin/bash

# Graphiti Chatbot Startup Script
# This script starts both the backend and frontend servers

echo "=========================================="
echo "  Graphiti Chatbot Startup"
echo "=========================================="
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${RED}Error: .env file not found!${NC}"
    echo "Please create a .env file with your OpenAI API key and Neo4j credentials."
    exit 1
fi

# Check if Neo4j is running
echo "Checking Neo4j connection..."
if nc -z localhost 7687 2>/dev/null; then
    echo -e "${GREEN}✓ Neo4j is running${NC}"
else
    echo -e "${RED}✗ Neo4j is not running${NC}"
    echo ""
    echo "Please start Neo4j first:"
    echo "  - Neo4j Desktop: Open and start your database"
    echo "  - Docker: docker run -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:5.22.0"
    echo ""
    read -p "Press Enter to continue anyway, or Ctrl+C to exit..."
fi

echo ""
echo "=========================================="
echo "  Starting Backend"
echo "=========================================="
echo ""

# Check if backend dependencies are installed
if [ ! -d "chat_backend/venv" ] && [ ! -f "chat_backend/.dependencies_installed" ]; then
    echo "Installing backend dependencies..."
    cd chat_backend
    pip install -r requirements.txt
    touch .dependencies_installed
    cd ..
fi

# Start backend in background
cd chat_backend
echo "Starting FastAPI backend on http://localhost:8000..."
python main.py > backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Wait for backend to be ready
echo "Waiting for backend to start..."
for i in {1..30}; do
    if curl -s http://localhost:8000/api/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Backend is ready${NC}"
        break
    fi
    sleep 1
    if [ $i -eq 30 ]; then
        echo -e "${RED}✗ Backend failed to start. Check chat_backend/backend.log${NC}"
        kill $BACKEND_PID 2>/dev/null
        exit 1
    fi
done

echo ""
echo "=========================================="
echo "  Starting Frontend"
echo "=========================================="
echo ""

# Check if frontend dependencies are installed
if [ ! -d "chat_frontend/node_modules" ]; then
    echo "Installing frontend dependencies..."
    cd chat_frontend
    npm install
    cd ..
fi

# Start frontend
cd chat_frontend
echo "Starting React frontend on http://localhost:3000..."
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "=========================================="
echo "  Chatbot Started Successfully!"
echo "=========================================="
echo ""
echo -e "${GREEN}Backend:${NC}  http://localhost:8000"
echo -e "${GREEN}Frontend:${NC} http://localhost:3000"
echo -e "${GREEN}API Docs:${NC} http://localhost:8000/docs"
echo -e "${GREEN}Neo4j:${NC}    http://localhost:7474"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    
    # Kill any remaining processes on ports 8000 and 3000
    lsof -ti:8000 | xargs kill -9 2>/dev/null
    lsof -ti:3000 | xargs kill -9 2>/dev/null
    
    echo "Servers stopped."
    exit 0
}

# Trap Ctrl+C and call cleanup
trap cleanup INT TERM

# Wait for both processes
wait
