#!/bin/bash

# Start backend in development mode

echo "🚀 Starting Backend in development mode..."
echo ""
echo "Backend available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "💡 Code changes will be applied automatically!"
echo ""

# Stop any existing containers
docker compose -f docker-compose.dev.yml --profile backend down

# Start services in development mode
docker compose -f docker-compose.dev.yml --profile backend up --build

# Cleanup on interrupt
trap "docker compose -f docker-compose.dev.yml --profile backend down" EXIT
