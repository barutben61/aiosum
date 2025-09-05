#!/bin/bash

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

show_help() {
    echo -e "${BLUE}EyayOS pgAdmin Management${NC}"
    echo "========================"
    echo "Commands:"
    echo "  start     - Start pgAdmin container"
    echo "  stop      - Stop pgAdmin container"
    echo "  restart   - Restart pgAdmin container"
    echo "  status    - Show pgAdmin status"
    echo "  logs      - Show pgAdmin logs"
    echo "  open      - Open pgAdmin in browser"
    echo "  info      - Show connection info"
}

start_pgadmin() {
    echo -e "${YELLOW}Starting pgAdmin...${NC}"
    
    # Check if container exists
    if docker ps -a --format "table {{.Names}}" | grep -q "eyayos-pgadmin"; then
        docker start eyayos-pgadmin
    else
        docker run --name eyayos-pgadmin \
            -p 5050:80 \
            -e 'PGADMIN_DEFAULT_EMAIL=admin@eyayos.com' \
            -e 'PGADMIN_DEFAULT_PASSWORD=admin123' \
            -d dpage/pgadmin4
    fi
    
    echo -e "${GREEN}✅ pgAdmin started!${NC}"
    show_info
}

stop_pgadmin() {
    echo -e "${YELLOW}Stopping pgAdmin...${NC}"
    docker stop eyayos-pgadmin
    echo -e "${GREEN}✅ pgAdmin stopped${NC}"
}

restart_pgadmin() {
    stop_pgadmin
    sleep 2
    start_pgadmin
}

show_status() {
    echo -e "${BLUE}pgAdmin Status:${NC}"
    echo "=============="
    
    if docker ps --format "table {{.Names}}\t{{.Status}}" | grep -q "eyayos-pgadmin"; then
        echo -e "${GREEN}✅ Running${NC}"
        docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep eyayos-pgadmin
    else
        echo -e "${RED}❌ Not running${NC}"
    fi
}

show_logs() {
    echo -e "${BLUE}pgAdmin Logs:${NC}"
    echo "============="
    docker logs eyayos-pgadmin --tail 50
}

open_browser() {
    echo -e "${YELLOW}Opening pgAdmin in browser...${NC}"
    
    # Try different browser commands
    if command -v xdg-open > /dev/null; then
        xdg-open http://localhost:5050
    elif command -v open > /dev/null; then
        open http://localhost:5050
    elif command -v firefox > /dev/null; then
        firefox http://localhost:5050 &
    elif command -v google-chrome > /dev/null; then
        google-chrome http://localhost:5050 &
    else
        echo "Please open http://localhost:5050 in your browser"
    fi
}

show_info() {
    echo ""
    echo -e "${BLUE}pgAdmin Connection Info:${NC}"
    echo "======================="
    echo "🌐 URL:      http://localhost:5050"
    echo "📧 Email:    admin@eyayos.com"
    echo "🔑 Password: admin123"
    echo ""
    echo -e "${BLUE}PostgreSQL Connection Info (for pgAdmin):${NC}"
    echo "========================================"
    echo "🏠 Host:     host.docker.internal (or localhost)"
    echo "🔌 Port:     5432"
    echo "👤 Username: eyayos"
    echo "🔑 Password: password"
    echo ""
    echo "📊 Databases:"
    echo "  • eyayos_auth      - User authentication"
    echo "  • eyayos_memory    - Memory and conversations"
    echo "  • eyayos_reasoning - Reasoning and decisions"
}

# Main script logic
case "$1" in
    "start")
        start_pgadmin
        ;;
    "stop")
        stop_pgadmin
        ;;
    "restart")
        restart_pgadmin
        ;;
    "status")
        show_status
        ;;
    "logs")
        show_logs
        ;;
    "open")
        open_browser
        ;;
    "info")
        show_info
        ;;
    "help"|"-h"|"--help"|"")
        show_help
        ;;
    *)
        echo -e "${RED}Unknown command: $1${NC}"
        show_help
        exit 1
        ;;
esac
