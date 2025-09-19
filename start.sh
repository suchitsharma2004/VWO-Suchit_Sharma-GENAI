#!/bin/bash
echo "=== Financial Document Analyzer Startup ==="

# Check if Redis is running, start it if not
if ! pgrep -x "redis-server" > /dev/null; then
    echo "Starting Redis server..."
    redis-server &
    sleep 2
else
    echo "Redis server already running"
fi

# Start Celery worker (optional - app works without it)
echo "Starting Celery worker (background tasks)..."
celery -A worker worker --loglevel=info &

# Wait for worker to initialize
sleep 3

# Start FastAPI application
echo "Starting FastAPI application..."
echo "🚀 Server will be available at: http://localhost:8000"
echo "📖 API Documentation: http://localhost:8000/docs"
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Keep the script running
wait
