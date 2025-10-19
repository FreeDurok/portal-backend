#!/bin/bash

# Stop backend development services
docker compose -f docker-compose.dev.yml --profile backend down

echo "✅ Backend stopped!"
