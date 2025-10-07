#!/bin/bash

# Finance API Startup Script
echo "🚀 Starting Finance Stock API..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
    echo "📝 Please edit .env file and add your Finnhub API key"
    echo "🔗 Get your free API key at: https://finnhub.io/"
    exit 1
fi

# Source environment variables
source .env

# Check if API key is set
if [ -z "$FINNHUB_API_KEY" ] || [ "$FINNHUB_API_KEY" = "your_finnhub_api_key_here" ]; then
    echo "❌ FINNHUB_API_KEY not set in .env file"
    echo "🔗 Get your free API key at: https://finnhub.io/"
    exit 1
fi

echo "✅ Environment configured"
echo "🐳 Building and starting Docker containers..."

# Build and start the service
docker-compose up --build

echo "🎉 Finance API is running at http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo "❤️  Health Check: http://localhost:8000/health"