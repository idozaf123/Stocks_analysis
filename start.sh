#!/bin/bash
# Quick Start Script - Stock Analysis Platform

echo "🚀 Starting Stock Analysis Platform..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+"
    exit 1
fi

# Check if Redis is running
if ! command -v redis-cli &> /dev/null; then
    echo "⚠️  Redis is not installed. Installing is recommended but optional for testing."
else
    if ! redis-cli ping &> /dev/null; then
        echo "⚠️  Redis is not running. Starting Redis..."
        redis-server --daemonize yes
    fi
fi

# Install Data Integration Service dependencies
echo "📦 Installing Data Integration Service dependencies..."
cd backend/data-integration
python3 -m venv venv
source venv/bin/activate
pip install -q -r requirements.txt

# Start Data Integration Service in background
echo "🔄 Starting Data Integration Service on port 8002..."
uvicorn app.main:app --host 0.0.0.0 --port 8002 &
DATA_PID=$!
echo "   PID: $DATA_PID"
deactivate

# Wait for service to start
sleep 3

# Install Analysis Engine dependencies
echo "📦 Installing Analysis Engine dependencies..."
cd ../analysis-engine
python3 -m venv venv
source venv/bin/activate
pip install -q -r requirements.txt

# Start Analysis Engine in background
echo "🔄 Starting Analysis Engine on port 8001..."
uvicorn app.main:app --host 0.0.0.0 --port 8001 &
ANALYSIS_PID=$!
echo "   PID: $ANALYSIS_PID"
deactivate

cd ../..

echo ""
echo "✅ Services are starting up..."
echo ""
echo "📊 Access the services:"
echo "   - Data Integration API: http://localhost:8002/docs"
echo "   - Analysis Engine API: http://localhost:8001/docs"
echo ""
echo "🧪 Test the platform:"
echo "   Run: python3 scripts/test_nvda.py"
echo ""
echo "🛑 To stop the services:"
echo "   kill $DATA_PID $ANALYSIS_PID"
echo ""
echo "   Or run: pkill -f uvicorn"
echo ""

# Save PIDs to file for easy stopping
echo "$DATA_PID" > .service_pids
echo "$ANALYSIS_PID" >> .service_pids

echo "Process IDs saved to .service_pids"
