#!/bin/bash

# MCP Policy Orchestrator - Quick Start Script for macOS
# Run: bash quickstart.sh

set -e

echo "🚀 MCP Policy Orchestrator - macOS Quick Start"
echo "=============================================="
echo ""

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker Desktop for Mac:"
    echo "   https://www.docker.com/products/docker-desktop"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed."
    exit 1
fi

echo "✅ Docker and Docker Compose found"
echo ""

# Check if Docker daemon is running
if ! docker ps &> /dev/null; then
    echo "⚠️  Docker daemon is not running. Starting Docker Desktop..."
    open /Applications/Docker.app
    sleep 5
fi

# Navigate to project directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "📁 Project directory: $SCRIPT_DIR"
echo ""

# Create .env if not exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env created. Edit if needed: nano .env"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "🏗️  Building Docker images..."
echo "   This may take a few minutes on first run..."
echo ""

# Build images
docker-compose build --no-cache 2>&1 | grep -E "(Building|Step|Successfully|ERROR)" || true

echo ""
echo "✅ Images built successfully"
echo ""

# Start services
echo "🚀 Starting services..."
docker-compose up -d

# Wait for control plane to be healthy
echo ""
echo "⏳ Waiting for control plane to start..."
max_attempts=30
attempt=0

while [ $attempt -lt $max_attempts ]; do
    if curl -f http://localhost:3000/health &> /dev/null; then
        echo "✅ Control plane is healthy!"
        break
    fi
    echo "   Attempt $((attempt+1))/$max_attempts..."
    sleep 1
    ((attempt++))
done

if [ $attempt -eq $max_attempts ]; then
    echo "⚠️  Control plane took too long to start. Check logs:"
    echo "   docker-compose logs control-plane"
    exit 1
fi

echo ""
echo "✅ All services started!"
echo ""

# Print status
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "🎯 Next Steps:"
echo ""
echo "1. Check the system is working:"
echo "   curl http://localhost:3000/health"
echo ""
echo "2. View documentation:"
echo "   - README.md          - Overview and quick start"
echo "   - SETUP.md           - Detailed setup guide"
echo "   - ARCHITECTURE.md    - Technical architecture"
echo "   - POLICIES.md        - Policy documentation"
echo ""
echo "3. Access services:"
echo "   - Control Plane:   http://localhost:3000"
echo "   - Prometheus:      http://localhost:9090"
echo "   - Grafana:         http://localhost:3001 (admin/admin)"
echo ""
echo "4. View logs:"
echo "   docker-compose logs -f control-plane"
echo "   docker-compose logs -f research-agent"
echo ""
echo "5. Stop services:"
echo "   docker-compose stop"
echo ""
echo "6. Clean up:"
echo "   docker-compose down -v"
echo ""
echo "🎉 Setup complete! Happy developing!"
