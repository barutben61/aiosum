#!/bin/bash

echo "📊 EyayOS Log Analysis"
echo "====================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

if [ ! -d "logs" ] || [ -z "$(ls -A logs/*.log 2>/dev/null)" ]; then
    echo "No log files found. Start EyayOS first."
    exit 1
fi

echo -e "${BLUE}Log File Summary:${NC}"
echo "=================="
for log_file in logs/*.log; do
    if [ -f "$log_file" ]; then
        service_name=$(basename "$log_file" .log)
        file_size=$(du -h "$log_file" | cut -f1)
        line_count=$(wc -l < "$log_file")
        
        printf "%-20s %8s %10s lines\n" "$service_name" "$file_size" "$line_count"
    fi
done

echo ""
echo -e "${YELLOW}Error Analysis:${NC}"
echo "==============="
total_errors=0
for log_file in logs/*.log; do
    if [ -f "$log_file" ]; then
        service_name=$(basename "$log_file" .log)
        error_count=$(grep -c -i "error\|exception\|failed\|traceback" "$log_file" 2>/dev/null || echo 0)
        
        if [ $error_count -gt 0 ]; then
            echo -e "${RED}$service_name: $error_count errors${NC}"
            total_errors=$((total_errors + error_count))
        else
            echo -e "${GREEN}$service_name: No errors${NC}"
        fi
    fi
done

echo ""
echo -e "${BLUE}Warning Analysis:${NC}"
echo "=================="
total_warnings=0
for log_file in logs/*.log; do
    if [ -f "$log_file" ]; then
        service_name=$(basename "$log_file" .log)
        warning_count=$(grep -c -i "warning\|warn" "$log_file" 2>/dev/null || echo 0)
        
        if [ $warning_count -gt 0 ]; then
            echo -e "${YELLOW}$service_name: $warning_count warnings${NC}"
            total_warnings=$((total_warnings + warning_count))
        else
            echo -e "${GREEN}$service_name: No warnings${NC}"
        fi
    fi
done

echo ""
echo -e "${BLUE}Recent Activity (Last 10 minutes):${NC}"
echo "=================================="
recent_time=$(date -d '10 minutes ago' '+%Y-%m-%d %H:%M' 2>/dev/null || date -v-10M '+%Y-%m-%d %H:%M' 2>/dev/null || echo "")

if [ ! -z "$recent_time" ]; then
    for log_file in logs/*.log; do
        if [ -f "$log_file" ]; then
            service_name=$(basename "$log_file" .log)
            recent_lines=$(grep "$recent_time\|$(date '+%Y-%m-%d %H:')" "$log_file" 2>/dev/null | wc -l)
            
            if [ $recent_lines -gt 0 ]; then
                echo -e "${GREEN}$service_name: $recent_lines recent log entries${NC}"
            else
                echo -e "${YELLOW}$service_name: No recent activity${NC}"
            fi
        fi
    done
else
    echo "Could not determine recent activity (date command issue)"
fi

echo ""
echo -e "${BLUE}Top Error Messages:${NC}"
echo "==================="
grep -h -i "error\|exception" logs/*.log 2>/dev/null | \
    sed 's/.*ERROR.*: //' | sed 's/.*Exception.*: //' | \
    sort | uniq -c | sort -nr | head -5 | \
    while read count message; do
        echo -e "${RED}$count times: $message${NC}"
    done

echo ""
echo -e "${BLUE}Summary:${NC}"
echo "========"
echo "Total Errors: $total_errors"
echo "Total Warnings: $total_warnings"

if [ $total_errors -eq 0 ] && [ $total_warnings -eq 0 ]; then
    echo -e "${GREEN}🎉 All services running smoothly!${NC}"
elif [ $total_errors -eq 0 ]; then
    echo -e "${YELLOW}⚠ Some warnings present but no errors${NC}"
else
    echo -e "${RED}❌ Errors detected - check individual services${NC}"
fi

echo ""
echo "Commands:"
echo "  ./manage_logs.sh errors    - Show detailed error logs"
echo "  ./manage_logs.sh tail      - Monitor logs in real-time"
echo "  ./monitor_logs.sh          - Colorized real-time monitoring"
