#!/bin/bash

# Morning Matcha Development Server
# Runs both backend and frontend in parallel

echo "🍵 Starting Morning Matcha..."
echo ""

# Check if we're in the right directory
if [ ! -d "server" ] || [ ! -d "client" ]; then
    echo "❌ Error: Please run this script from the morning-matcha root directory"
    exit 1
fi

# Check for Python virtual environment
if [ ! -d "server/venv" ]; then
    echo "📦 Creating Python virtual environment..."
    cd server
    python3 -m venv venv
    cd ..
fi

# Check for .env file
if [ ! -f "server/.env" ]; then
    echo "⚠️  Warning: server/.env not found"
    echo "Creating from .env.example..."
    cp server/.env.example server/.env
    echo "⚠️  Please edit server/.env and add your OPENAI_API_KEY"
    echo ""
fi

# Install backend dependencies
echo "📦 Installing backend dependencies..."
cd server
source venv/bin/activate
pip install -q -r requirements.txt
cd ..

# Install frontend dependencies
if [ ! -d "client/node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    cd client
    npm install
    cd ..
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Starting servers..."
echo "  Backend:  http://localhost:8000"
echo "  Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down servers..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit 0
}

trap cleanup INT TERM

# Start backend
cd server
source venv/bin/activate
python main.py &
BACKEND_PID=$!
cd ..

# Give backend time to start
sleep 2

# Start frontend
cd client
npm run dev &
FRONTEND_PID=$!
cd ..

# Wait for both processes
wait

