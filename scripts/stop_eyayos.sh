#!/bin/bash

echo "🛑 Stopping EyayOS AI Operating System..."
echo "======================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to stop a service
stop_service() {
    local service_name=$1
    local pid_file="/tmp/eyayos_${service_name}.pid"
    
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if kill -0 $pid 2>/dev/null; then
            echo -e "${YELLOW}Stopping ${service_name} (PID: $pid)...${NC}"
            kill $pid
            sleep 2
            
            # Force kill if still running
            if kill -0 $pid 2>/dev/null; then
                echo -e "${RED}Force killing ${service_name}...${NC}"
                kill -9 $pid
            fi
            
            echo -e "${GREEN}✓ ${service_name} stopped${NC}"
        else
            echo -e "${YELLOW}${service_name} was not running${NC}"
        fi
        rm -f "$pid_file"
    else
        echo -e "${YELLOW}No PID file found for ${service_name}${NC}"
    fi
}

# Stop services
services=("gateway" "reasoning-service" "vision-service" "speech-service" "memory-service" "nlp-service" "auth-service")

for service in "${services[@]}"; do
    stop_service "$service"
done

# Fallback: kill by port
echo -e "${YELLOW}Cleaning up any remaining processes...${NC}"
ports=(8000 8001 8002 8003 8004 8005 8006)

for port in "${ports[@]}"; do
    pid=$(lsof -ti:$port 2>/dev/null)
    if [ ! -z "$pid" ]; then
        echo -e "${YELLOW}Killing process on port $port (PID: $pid)${NC}"
        kill -9 $pid 2>/dev/null
    fi
done

echo ""
echo -e "${GREEN}🏁 EyayOS AI Operating System stopped successfully!${NC}"
