#!/bin/bash

echo "📊 EyayOS AI Operating System Status"
echo "===================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check service status
check_service() {
    local name=$1
    local port=$2
    local pid_file="/tmp/eyayos_${name}.pid"
    
    printf "%-20s" "$name:"
    
    # Check if PID file exists and process is running
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if kill -0 $pid 2>/dev/null; then
            # Check if service responds to health check
            if curl -s "http://localhost:$port/health" > /dev/null 2>&1; then
                echo -e "${GREEN}✓ Running (PID: $pid, Port: $port)${NC}"
                return 0
            else
                echo -e "${YELLOW}⚠ Process running but not responding (PID: $pid)${NC}"
                return 1
            fi
        else
            echo -e "${RED}✗ PID file exists but process not running${NC}"
            rm -f "$pid_file"
            return 1
        fi
    else
        # Check if something is running on the port
        if lsof -ti:$port > /dev/null 2>&1; then
            echo -e "${YELLOW}⚠ Port $port in use but no PID file${NC}"
            return 1
        else
            echo -e "${RED}✗ Not running${NC}"
            return 1
        fi
    fi
}

# Check all services
services=(
    "auth-service:8001"
    "nlp-service:8002"
    "memory-service:8003"
    "speech-service:8004"
    "vision-service:8005"
    "reasoning-service:8006"
    "gateway:8000"
)

running_count=0
total_count=${#services[@]}

for service in "${services[@]}"; do
    name="${service%%:*}"
    port="${service##*:}"
    
    if check_service "$name" "$port"; then
        ((running_count++))
    fi
done

echo ""
echo "Summary: $running_count/$total_count services running"

if [ $running_count -eq $total_count ]; then
    echo -e "${GREEN}🎉 All services are running perfectly!${NC}"
elif [ $running_count -gt 0 ]; then
    echo -e "${YELLOW}⚠ Some services need attention${NC}"
else
    echo -e "${RED}❌ No services are running${NC}"
fi

# Show gateway services status if gateway is running
if curl -s "http://localhost:8000/health" > /dev/null 2>&1; then
    echo ""
    echo -e "${BLUE}Gateway Services Status:${NC}"
    curl -s "http://localhost:8000/services/status" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    for service, info in data.get('services', {}).items():
        status = info.get('status', 'unknown')
        if status == 'healthy':
            print(f'  ✓ {service.capitalize()}: {status}')
        else:
            print(f'  ✗ {service.capitalize()}: {status}')
except:
    print('  Could not fetch gateway status')
"
fi

echo ""
echo "Logs available in: ./logs/"
echo "Commands: ./start_eyayos.sh | ./stop_eyayos.sh | ./status_eyayos.sh"
