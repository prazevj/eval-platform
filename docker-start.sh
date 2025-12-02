#!/bin/bash

# Docker Quick Start Script for Agentic Workflow Application

set -e

echo "🐳 Agentic Workflow App - Docker Setup"
echo "======================================"

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from template..."
    cp .env.template .env
    echo "✅ Created .env file"
    echo ""
    echo "📝 Please edit .env file and add your API keys:"
    echo "   - LANGFUSE_PUBLIC_KEY"
    echo "   - LANGFUSE_SECRET_KEY"
    echo "   - AZURE_OPENAI_ENDPOINT"
    echo "   - AZURE_OPENAI_API_KEY"
    echo "   (and any optional providers)"
    echo ""
    read -p "Press Enter after you've configured .env file..."
fi

# Create data directories
echo "📁 Creating data directories..."
mkdir -p data/chromadb data/uploads
echo "✅ Data directories created"

# Build and start
echo ""
echo "🔨 Building Docker image..."
docker-compose build

echo ""
echo "🚀 Starting application..."
docker-compose up -d

echo ""
echo "✅ Application is starting!"
echo ""
echo "📊 Check status: docker-compose ps"
echo "📋 View logs: docker-compose logs -f"
echo "🌐 Access app: http://localhost:8501"
echo "🛑 Stop app: docker-compose down"
echo ""
echo "Waiting for application to be healthy..."

# Wait for health check
max_attempts=30
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if docker-compose ps | grep -q "healthy"; then
        echo "✅ Application is healthy and ready!"
        echo "🌐 Open http://localhost:8501 in your browser"
        exit 0
    fi
    echo -n "."
    sleep 2
    attempt=$((attempt + 1))
done

echo ""
echo "⚠️  Application is taking longer than expected to start"
echo "📋 Check logs with: docker-compose logs -f"
