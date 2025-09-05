#!/bin/bash

echo "🔐 Creating Default EyayOS Users..."
echo "=================================="

# Wait for services to be ready
echo "Waiting for services to start..."
sleep 5

# Create default users
echo "Creating default users..."

# Admin user
./manage_users.sh create admin admin@eyayos.com admin123

# Test user
./manage_users.sh create testuser test@eyayos.com test123

# Gateway user (if not exists)
./manage_users.sh create gatewayuser gateway@eyayos.com test123

# Demo user
./manage_users.sh create demo demo@eyayos.com demo123

echo ""
echo "✅ Default users created!"
echo ""
echo "Available users:"
echo "  • admin / admin123"
echo "  • testuser / test123"
echo "  • gatewayuser / test123"
echo "  • demo / demo123"
echo ""
echo "Use './manage_users.sh list' to see all users"
