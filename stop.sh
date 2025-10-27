#!/bin/bash
# Stop all services

echo "🛑 Stopping Stock Analysis Platform services..."

if [ -f .service_pids ]; then
    while read pid; do
        if ps -p $pid > /dev/null; then
            kill $pid
            echo "   Stopped process $pid"
        fi
    done < .service_pids
    rm .service_pids
    echo "✅ Services stopped"
else
    echo "   Stopping all uvicorn processes..."
    pkill -f "uvicorn app.main:app"
    echo "✅ Done"
fi
