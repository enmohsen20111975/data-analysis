#!/bin/bash

# PowerPy Phase 3 - Stop Script
# Graceful shutdown of all services

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMPOSE_FILE="${SCRIPT_DIR}/docker-compose.phase3.yml"

case "${1:-}" in
    "stop")
        print_status "Stopping PowerPy services..."
        docker-compose -f "$COMPOSE_FILE" down
        print_success "All services stopped"
        ;;
    "clean")
        print_warning "This will remove all containers, volumes, and data. Are you sure? (y/N)"
        read -r response
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            print_status "Cleaning up all PowerPy data..."
            docker-compose -f "$COMPOSE_FILE" down -v
            docker-compose -f "$COMPOSE_FILE" rm -f
            print_success "Cleanup completed"
        else
            print_status "Cleanup cancelled"
        fi
        ;;
    *)
        docker-compose -f "$COMPOSE_FILE" down
        ;;
esac