#!/bin/bash

echo "🚀 Starting EyayOS AI Operating System..."
echo "========================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get absolute path of current directory
EYAYOS_ROOT=$(pwd)

# Function to start a service
start_service() {
    local service_name=$1
    local service_path=$2
    local port=$3
    local log_file="$EYAYOS_ROOT/logs/${service_name}.log"
    
    echo -e "${BLUE}Starting ${service_name}...${NC}"
    
    # Create log file with header
    echo "=== EyayOS $service_name Log - Started at $(date) ===" > "$log_file"
    
    cd "$EYAYOS_ROOT/$service_path"
    nohup poetry run uvicorn app.main:app --reload --port $port >> "$log_file" 2>&1 &
    local pid=$!
    echo $pid > "/tmp/eyayos_${service_name}.pid"
    
    # Wait a moment and check if service started
    sleep 3
    if kill -0 $pid 2>/dev/null; then
        echo -e "${GREEN}✓ ${service_name} started successfully (PID: $pid, Port: $port)${NC}"
        echo "$(date): Service started successfully (PID: $pid)" >> "$log_file"
    else
        echo -e "${RED}✗ Failed to start ${service_name}${NC}"
        echo "$(date): Failed to start service" >> "$log_file"
    fi
    
    cd "$EYAYOS_ROOT"
}

# Create logs directory
mkdir -p logs

# Clean old logs if they're too big (>10MB)
echo -e "${YELLOW}Checking log sizes...${NC}"
for log_file in logs/*.log; do
    if [ -f "$log_file" ]; then
        size=$(stat -f%z "$log_file" 2>/dev/null || stat -c%s "$log_file" 2>/dev/null || echo 0)
        if [ $size -gt 10485760 ]; then  # 10MB
            backup_name="${log_file%.log}_backup_$(date +%Y%m%d_%H%M%S).log"
            mv "$log_file" "$backup_name"
            echo -e "${YELLOW}  Backed up large log: $(basename "$log_file") -> $(basename "$backup_name")${NC}"
        fi
    fi
done

# Start services in order
echo -e "${YELLOW}Starting core services...${NC}"

start_service "auth-service" "services/auth-service" 8001
start_service "nlp-service" "services/nlp-service" 8002
start_service "memory-service" "services/memory-service" 8003
start_service "speech-service" "services/speech-service" 8004
start_service "vision-service" "services/vision-service" 8005
start_service "reasoning-service" "services/reasoning-service" 8006

echo -e "${YELLOW}Starting API Gateway...${NC}"
start_service "gateway" "gateway" 8000

echo ""
echo -e "${GREEN}🎉 EyayOS AI Operating System started successfully!${NC}"
echo ""
echo "Services running on:"
echo "  • API Gateway:       http://localhost:8000"
echo "  • Auth Service:      http://localhost:8001"
echo "  • NLP Service:       http://localhost:8002"
echo "  • Memory Service:    http://localhost:8003"
echo "  • Speech Service:    http://localhost:8004"
echo "  • Vision Service:    http://localhost:8005"
echo "  • Reasoning Service: http://localhost:8006"
echo ""
echo -e "${BLUE}Log Management:${NC}"
echo "  • View logs:         ./manage_logs.sh show [service]"
echo "  • Tail logs:         ./manage_logs.sh tail [service]"
echo "  • Show errors:       ./manage_logs.sh errors"
echo "  • Log sizes:         ./manage_logs.sh size"
echo ""
echo -e "${BLUE}Checking services health in 10 seconds...${NC}"
sleep 10

# Health check
echo "Health Check Results:"
echo "===================="
services=("8001:Auth" "8002:NLP" "8003:Memory" "8004:Speech" "8005:Vision" "8006:Reasoning" "8000:Gateway")

for service in "${services[@]}"; do
    port="${service%%:*}"
    name="${service##*:}"
    
    if curl -s "http://localhost:$port/health" > /dev/null; then
        echo -e "${GREEN}✓ $name Service (port $port) - Healthy${NC}"
    else
        echo -e "${RED}✗ $name Service (port $port) - Not responding${NC}"
        echo "  Check logs: ./manage_logs.sh show ${name,,}-service"
    fi
done

echo ""
echo -e "${GREEN}EyayOS is ready to use! 🤖${NC}"
echo ""
echo "Quick commands:"
echo "  ./status_eyayos.sh     - Check all services status"
echo "  ./manage_logs.sh tail  - Watch all logs in real-time"
echo "  ./stop_eyayos.sh       - Stop all services"
