#!/bin/bash

echo "🔄 Restarting EyayOS AI Operating System..."
echo "=========================================="

./stop_eyayos.sh
sleep 5
./start_eyayos.sh
