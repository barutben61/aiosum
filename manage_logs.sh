#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

show_help() {
    echo "EyayOS Log Management"
    echo "===================="
    echo "Usage: $0 [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  show [service]     - Show logs for a service (or all)"
    echo "  tail [service]     - Tail logs for a service (or all)"
    echo "  clean              - Clean all log files"
    echo "  rotate             - Rotate log files"
    echo "  size               - Show log file sizes"
    echo "  errors             - Show only error lines from all logs"
    echo ""
    echo "Services: auth-service, nlp-service, memory-service, speech-service,"
    echo "          vision-service, reasoning-service, gateway"
    echo ""
    echo "Examples:"
    echo "  $0 show gateway"
    echo "  $0 tail auth-service"
    echo "  $0 errors"
}

show_logs() {
    local service=$1
    
    if [ -z "$service" ]; then
        echo -e "${BLUE}Showing all service logs:${NC}"
        echo "========================"
        for log_file in logs/*.log; do
            if [ -f "$log_file" ]; then
                echo -e "\n${YELLOW}=== $(basename "$log_file") ===${NC}"
                tail -20 "$log_file"
            fi
        done
    else
        local log_file="logs/${service}.log"
        if [ -f "$log_file" ]; then
            echo -e "${BLUE}Showing logs for $service:${NC}"
            echo "=========================="
            cat "$log_file"
        else
            echo -e "${RED}Log file not found: $log_file${NC}"
        fi
    fi
}

tail_logs() {
    local service=$1
    
    if [ -z "$service" ]; then
        echo -e "${BLUE}Tailing all service logs (Ctrl+C to stop):${NC}"
        echo "=========================================="
        tail -f logs/*.log 2>/dev/null
    else
        local log_file="logs/${service}.log"
        if [ -f "$log_file" ]; then
            echo -e "${BLUE}Tailing logs for $service (Ctrl+C to stop):${NC}"
            echo "============================================"
            tail -f "$log_file"
        else
            echo -e "${RED}Log file not found: $log_file${NC}"
        fi
    fi
}

clean_logs() {
    echo -e "${YELLOW}Cleaning log files...${NC}"
    
    if [ -d "logs" ]; then
        # Backup current logs if they exist
        if ls logs/*.log 1> /dev/null 2>&1; then
            backup_dir="logs/backup_$(date +%Y%m%d_%H%M%S)"
            mkdir -p "$backup_dir"
            mv logs/*.log "$backup_dir/"
            echo -e "${GREEN}✓ Old logs backed up to: $backup_dir${NC}"
        fi
        
        echo -e "${GREEN}✓ Log files cleaned${NC}"
    else
        echo -e "${YELLOW}No logs directory found${NC}"
    fi
}

rotate_logs() {
    echo -e "${YELLOW}Rotating log files...${NC}"
    
    for log_file in logs/*.log; do
        if [ -f "$log_file" ]; then
            local base_name=$(basename "$log_file" .log)
            local timestamp=$(date +%Y%m%d_%H%M%S)
            local rotated_name="logs/${base_name}_${timestamp}.log"
            
            mv "$log_file" "$rotated_name"
            touch "$log_file"
            echo -e "${GREEN}✓ Rotated: $log_file -> $rotated_name${NC}"
        fi
    done
}

show_sizes() {
    echo -e "${BLUE}Log file sizes:${NC}"
    echo "==============="
    
    if [ -d "logs" ]; then
        du -h logs/*.log 2>/dev/null | sort -hr || echo "No log files found"
        echo ""
        echo -e "${YELLOW}Total logs directory size:${NC}"
        du -sh logs/
    else
        echo "No logs directory found"
    fi
}

show_errors() {
    echo -e "${RED}Error lines from all logs:${NC}"
    echo "=========================="
    
    for log_file in logs/*.log; do
        if [ -f "$log_file" ]; then
            local service_name=$(basename "$log_file" .log)
            local errors=$(grep -i "error\|exception\|failed\|traceback" "$log_file" 2>/dev/null)
            
            if [ ! -z "$errors" ]; then
                echo -e "\n${YELLOW}=== $service_name ===${NC}"
                echo "$errors" | tail -10
            fi
        fi
    done
}

# Main script logic
case "$1" in
    "show")
        show_logs "$2"
        ;;
    "tail")
        tail_logs "$2"
        ;;
    "clean")
        clean_logs
        ;;
    "rotate")
        rotate_logs
        ;;
    "size")
        show_sizes
        ;;
    "errors")
        show_errors
        ;;
    "help"|"-h"|"--help"|"")
        show_help
        ;;
    *)
        echo -e "${RED}Unknown command: $1${NC}"
        echo "Use '$0 help' for usage information"
        exit 1
        ;;
esac
