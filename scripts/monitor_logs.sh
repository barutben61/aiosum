#!/bin/bash

# Real-time log monitoring with filtering
echo "🔍 EyayOS Real-time Log Monitor"
echo "==============================="
echo "Press Ctrl+C to stop"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Create a named pipe for log aggregation
PIPE="/tmp/eyayos_logs_pipe"
mkfifo "$PIPE" 2>/dev/null

# Function to colorize log lines
colorize_log() {
    while IFS= read -r line; do
        if [[ $line == *"ERROR"* ]] || [[ $line == *"Exception"* ]] || [[ $line == *"Failed"* ]]; then
            echo -e "${RED}$line${NC}"
        elif [[ $line == *"WARNING"* ]] || [[ $line == *"WARN"* ]]; then
            echo -e "${YELLOW}$line${NC}"
        elif [[ $line == *"INFO"* ]] || [[ $line == *"Started"* ]] || [[ $line == *"✓"* ]]; then
            echo -e "${GREEN}$line${NC}"
        elif [[ $line == *"DEBUG"* ]]; then
            echo -e "${BLUE}$line${NC}"
        else
            echo "$line"
        fi
    done
}

# Start tailing all log files
if ls logs/*.log 1> /dev/null 2>&1; then
    tail -f logs/*.log 2>/dev/null | colorize_log
else
    echo "No log files found. Start EyayOS first with ./start_eyayos.sh"
fi

# Cleanup
rm -f "$PIPE" 2>/dev/null
