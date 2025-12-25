#!/bin/bash

# Household AI Startup Script
export HOME=/home/pi
cd /home/pi/household-ai || exit 1

# Wait for network
sleep 10

# Activate virtual environment
if [ -f venv/bin/activate ]; then
    source venv/bin/activate
else
    echo "ERROR: Virtual environment not found"
    exit 1
fi

# Check if Python is available
if ! command -v python &> /dev/null; then
    echo "ERROR: Python not found in virtual environment"
    exit 1
fi

# Start the application
exec python simple_web.py
EOF
