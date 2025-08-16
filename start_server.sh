#!/bin/bash

echo "🚀 Starting Paper IDE Server..."
echo "================================"

# Navigate to backend directory
cd backend

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if all dependencies are installed
echo "🔍 Checking dependencies..."
python3 test_setup.py

if [ $? -eq 0 ]; then
    echo "✅ All dependencies satisfied!"
    echo ""
    echo "🌐 Starting FastAPI server on http://localhost:8000"
    echo "📖 API Documentation will be available at http://localhost:8000/docs"
    echo "🔧 Interactive API explorer at http://localhost:8000/redoc"
    echo ""
    echo "Press Ctrl+C to stop the server"
    echo "================================"
    
    # Start the server
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
else
    echo "❌ Dependencies check failed. Please install missing dependencies."
    exit 1
fi
