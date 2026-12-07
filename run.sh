#!/bin/bash

cd "$(dirname "$0")"
source venv/bin/activate
echo "Starting fake site on 127.0.0.1:5003..."
python app.py > server.log 2>&1 &
SERVER_PID=$!
trap 'kill $SERVER_PID'
trap 'kill $SERVER_PID 2>/dev/null' EXIT
sleep 2
python attack.py | tee report.txt
echo "Done. Report saved to report.txt. Stopping site."
