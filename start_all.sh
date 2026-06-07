#!/bin/bash
# Start ReelReads Main Program + all 4 microservices in separate processes.
# Run from CS361_Main_Program/:  ./start_all.sh

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT/reelreads" || exit 1

echo "Starting 5 processes (Main Program + 4 microservices)..."
python ../microservices/user_auth_service.py &
python ../microservices/quote_service.py &
python ../microservices/recommendation_service.py &
python ../microservices/mood_service.py &
sleep 1
python app.py
