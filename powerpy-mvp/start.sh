#!/bin/bash

# PowerPy MVP Startup Script
# This script sets up and runs the PowerPy Business Intelligence Platform

set -e

echo "🚀 Starting PowerPy MVP - Business Intelligence Platform"
echo "=============================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not available. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
mkdir -p data exports

# Build and start the application
echo "🔧 Building PowerPy application..."
docker-compose build

echo "🚀 Starting PowerPy services..."
docker-compose up -d

# Wait for the application to be ready
echo "⏳ Waiting for PowerPy to start..."
sleep 10

# Check if the service is running
if curl -f http://localhost:8501/_stcore/health > /dev/null 2>&1; then
    echo "✅ PowerPy MVP is running!"
    echo ""
    echo "🌐 Access your application at: http://localhost:8501"
    echo ""
    echo "📊 Features available:"
    echo "  • Data Upload (CSV, Excel, JSON)"
    echo "  • Visual Query Language (VQL) Builder"
    echo "  • Interactive Visualizations"
    echo "  • Dashboard Builder"
    echo "  • Data Export & Sharing"
    echo ""
    echo "🛑 To stop the application: docker-compose down"
    echo ""
else
    echo "❌ PowerPy failed to start. Check logs with: docker-compose logs"
    exit 1
fi