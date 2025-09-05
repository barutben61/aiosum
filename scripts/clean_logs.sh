#!/bin/bash

echo "🧹 Cleaning EyayOS logs..."

if [ -d "logs" ]; then
    rm -f logs/*.log
    echo "✓ Log files cleaned"
else
    echo "No logs directory found"
fi

# Clean PID files
rm -f /tmp/eyayos_*.pid
echo "✓ PID files cleaned"

echo "🎉 Cleanup completed!"
