#!/bin/bash

# PowerPy Phase 3 - Complete Startup Script
# Production-ready deployment with authentication, multi-tenancy, and monitoring

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_NAME="PowerPy"
VERSION="3.0.0"
ENV_FILE="${SCRIPT_DIR}/.env"
COMPOSE_FILE="${SCRIPT_DIR}/docker-compose.phase3.yml"

# Print colored output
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

print_header() {
    echo -e "${PURPLE}========================================${NC}"
    echo -e "${PURPLE}  🚀 $PROJECT_NAME v$VERSION Startup${NC}"
    echo -e "${PURPLE}========================================${NC}"
    echo
}

# Check system requirements
check_requirements() {
    print_status "Checking system requirements..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check available disk space (minimum 5GB)
    available_space=$(df . | awk 'NR==2 {print $4}')
    if [ "$available_space" -lt 5242880 ]; then  # 5GB in KB
        print_warning "Less than 5GB disk space available. Consider freeing up space."
    fi
    
    # Check memory
    if command -v free &> /dev/null; then
        memory_gb=$(free -g | awk 'NR==2{print $2}')
        if [ "$memory_gb" -lt 4 ]; then
            print_warning "Less than 4GB RAM available. Performance may be affected."
        fi
    fi
    
    print_success "System requirements check passed"
}

# Load environment configuration
load_environment() {
    print_status "Loading environment configuration..."
    
    if [ ! -f "$ENV_FILE" ]; then
        print_warning "Environment file not found. Creating from template..."
        cp "${SCRIPT_DIR}/.env.template" "$ENV_FILE"
        print_warning "Please edit $ENV_FILE with your actual configuration values."
        print_warning "Press Enter to continue after editing the file..."
        read -p ""
    fi
    
    # Source the environment file
    set -a  # automatically export all variables
    source "$ENV_FILE"
    set +a
    
    # Validate required environment variables
    required_vars=("SECRET_KEY" "POSTGRES_PASSWORD" "REDIS_PASSWORD")
    missing_vars=()
    
    for var in "${required_vars[@]}"; do
        if [ -z "${!var}" ] || [[ "${!var}" == *"change-this"* ]]; then
            missing_vars+=("$var")
        fi
    done
    
    if [ ${#missing_vars[@]} -gt 0 ]; then
        print_error "Missing or placeholder values found for: ${missing_vars[*]}"
        print_error "Please update these variables in $ENV_FILE:"
        for var in "${missing_vars[@]}"; do
            print_error "  - $var"
        done
        exit 1
    fi
    
    print_success "Environment configuration loaded"
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    directories=(
        "data/datasets"
        "data/queries" 
        "data/cache"
        "logs"
        "temp"
        "ssl"
        "backups"
    )
    
    for dir in "${directories[@]}"; do
        if [ ! -d "$dir" ]; then
            mkdir -p "$dir"
            print_status "Created directory: $dir"
        fi
    done
    
    # Set proper permissions
    chmod 755 data logs temp backups
    chmod 700 ssl
    
    print_success "Directories created"
}

# Setup SSL certificates (if enabled)
setup_ssl() {
    if [ "$ENABLE_SSL" = "true" ]; then
        print_status "Setting up SSL certificates..."
        
        if [ ! -f "$SSL_CERT_PATH" ] || [ ! -f "$SSL_KEY_PATH" ]; then
            print_warning "SSL certificates not found. Generating self-signed certificates..."
            
            openssl req -x509 -newkey rsa:4096 -keyout "$SSL_KEY_PATH" -out "$SSL_CERT_PATH" \
                -days 365 -nodes -subj "/C=US/ST=State/L=City/O=Organization/CN=$DOMAIN_NAME"
            
            print_warning "Self-signed certificates generated. For production, use proper SSL certificates."
        else
            print_success "SSL certificates found"
        fi
    else
        print_status "SSL disabled in configuration"
    fi
}

# Pre-flight checks
preflight_checks() {
    print_status "Running pre-flight checks..."
    
    # Check port availability
    ports=(80 443 8000 8501 5432 6379)
    occupied_ports=()
    
    for port in "${ports[@]}"; do
        if netstat -tuln 2>/dev/null | grep -q ":$port "; then
            occupied_ports+=("$port")
        fi
    done
    
    if [ ${#occupied_ports[@]} -gt 0 ]; then
        print_warning "The following ports are already in use: ${occupied_ports[*]}"
        print_warning "This may cause conflicts. Consider stopping other services."
    fi
    
    # Check Docker network
    if docker network ls | grep -q "powerpy_network"; then
        print_status "Docker network 'powerpy_network' already exists"
    else
        print_status "Docker network will be created on first startup"
    fi
    
    print_success "Pre-flight checks completed"
}

# Start services
start_services() {
    print_status "Starting $PROJECT_NAME services..."
    
    # Pull latest images
    print_status "Pulling Docker images..."
    docker-compose -f "$COMPOSE_FILE" pull --quiet
    
    # Build custom images
    print_status "Building custom Docker images..."
    docker-compose -f "$COMPOSE_FILE" build --parallel
    
    # Start core services first
    print_status "Starting core services (PostgreSQL, Redis)..."
    docker-compose -f "$COMPOSE_FILE" up -d postgres redis
    
    # Wait for databases to be ready
    print_status "Waiting for databases to be ready..."
    for i in {1..30}; do
        if docker-compose -f "$COMPOSE_FILE" exec -T postgres pg_isready -U powerpy_user -d powerpy >/dev/null 2>&1; then
            break
        fi
        echo -n "."
        sleep 2
    done
    echo
    
    for i in {1..30}; do
        if docker-compose -f "$COMPOSE_FILE" exec -T redis redis-cli ping | grep -q PONG; then
            break
        fi
        echo -n "."
        sleep 2
    done
    echo
    
    print_success "Core services are ready"
    
    # Start application services
    print_status "Starting application services (Backend, Frontend)..."
    docker-compose -f "$COMPOSE_FILE" up -d backend frontend
    
    # Wait for backend to be ready
    print_status "Waiting for backend service to be ready..."
    for i in {1..60}; do
        if curl -f http://localhost:8000/health >/dev/null 2>&1; then
            break
        fi
        echo -n "."
        sleep 2
    done
    echo
    
    # Wait for frontend to be ready
    print_status "Waiting for frontend service to be ready..."
    for i in {1..60}; do
        if curl -f http://localhost:8501/_stcore/health >/dev/null 2>&1; then
            break
        fi
        echo -n "."
        sleep 2
    fi
    echo
    
    # Start reverse proxy
    print_status "Starting reverse proxy..."
    docker-compose -f "$COMPOSE_FILE" up -d nginx
    
    # Start monitoring (if enabled)
    if [ "$ENABLE_MONITORING" = "true" ]; then
        print_status "Starting monitoring services..."
        docker-compose -f "$COMPOSE_FILE" --profile monitoring up -d prometheus grafana
    fi
    
    print_success "All services started successfully"
}

# Verify deployment
verify_deployment() {
    print_status "Verifying deployment..."
    
    # Check service health
    services=("postgres" "redis" "backend" "frontend")
    failed_services=()
    
    for service in "${services[@]}"; do
        if docker-compose -f "$COMPOSE_FILE" ps "$service" | grep -q "Up"; then
            print_success "$service is running"
        else
            failed_services+=("$service")
            print_error "$service is not running"
        fi
    done
    
    if [ ${#failed_services[@]} -eq 0 ]; then
        print_success "All services are running successfully"
        
        # Test API endpoints
        if curl -f http://localhost:8000/health >/dev/null 2>&1; then
            print_success "Backend API is responding"
        else
            print_warning "Backend API health check failed"
        fi
        
        if curl -f http://localhost:8501/_stcore/health >/dev/null 2>&1; then
            print_success "Frontend is responding"
        else
            print_warning "Frontend health check failed"
        fi
    else
        print_error "Some services failed to start: ${failed_services[*]}"
        return 1
    fi
}

# Show service information
show_service_info() {
    echo
    print_header
    echo -e "${GREEN}🎉 $PROJECT_NAME v$VERSION is now running!${NC}"
    echo
    echo -e "${CYAN}📊 Access Information:${NC}"
    echo -e "  • Frontend:     ${BLUE}http://localhost:8501${NC}"
    echo -e "  • Backend API:  ${BLUE}http://localhost:8000${NC}"
    echo -e "  • API Docs:     ${BLUE}http://localhost:8000/docs${NC}"
    echo -e "  • Grafana:      ${BLUE}http://localhost:3000${NC} (admin/${GRAFANA_PASSWORD:-admin})"
    echo
    echo -e "${CYAN}🔧 Management Commands:${NC}"
    echo -e "  • View logs:    ${YELLOW}docker-compose -f docker-compose.phase3.yml logs -f${NC}"
    echo -e "  • Stop:         ${YELLOW}./stop.sh${NC}"
    echo -e "  • Restart:      ${YELLOW}./start.sh${NC}"
    echo -e "  • Status:       ${YELLOW}docker-compose -f docker-compose.phase3.yml ps${NC}"
    echo
    echo -e "${CYAN}📋 Next Steps:${NC}"
    echo -e "  1. Open http://localhost:8501 in your browser"
    echo -e "  2. Register your first user account"
    echo -e "  3. Upload your first dataset"
    echo -e "  4. Create your first visualization"
    echo -e "  5. Build your first dashboard"
    echo
    echo -e "${YELLOW}⚠️  Important:${NC}"
    echo -e "  • Update security passwords in .env file"
    echo -e "  • Configure proper SSL certificates for production"
    echo -e "  • Set up regular database backups"
    echo -e "  • Review and adjust resource limits as needed"
    echo
}

# Handle arguments
case "${1:-}" in
    "start")
        print_header
        check_requirements
        load_environment
        create_directories
        setup_ssl
        preflight_checks
        start_services
        verify_deployment
        show_service_info
        ;;
    "stop")
        print_header
        print_status "Stopping $PROJECT_NAME services..."
        docker-compose -f "$COMPOSE_FILE" down
        print_success "All services stopped"
        ;;
    "restart")
        print_header
        print_status "Restarting $PROJECT_NAME services..."
        docker-compose -f "$COMPOSE_FILE" restart
        print_success "All services restarted"
        ;;
    "status")
        print_header
        docker-compose -f "$COMPOSE_FILE" ps
        ;;
    "logs")
        print_header
        docker-compose -f "$COMPOSE_FILE" logs -f "${2:-}"
        ;;
    "clean")
        print_header
        print_warning "This will remove all containers, volumes, and data. Are you sure? (y/N)"
        read -r response
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            print_status "Cleaning up all $PROJECT_NAME data..."
            docker-compose -f "$COMPOSE_FILE" down -v
            docker-compose -f "$COMPOSE_FILE" rm -f
            print_success "Cleanup completed"
        else
            print_status "Cleanup cancelled"
        fi
        ;;
    "backup")
        print_header
        print_status "Creating backup..."
        timestamp=$(date +"%Y%m%d_%H%M%S")
        backup_dir="backups/backup_${timestamp}"
        mkdir -p "$backup_dir"
        
        # Backup database
        docker-compose -f "$COMPOSE_FILE" exec -T postgres pg_dump -U powerpy_user powerpy > "$backup_dir/database.sql"
        
        # Backup data directory
        tar -czf "$backup_dir/data.tar.gz" data/
        
        # Backup configuration
        cp .env "$backup_dir/"
        
        print_success "Backup created: $backup_dir"
        ;;
    "update")
        print_header
        print_status "Updating $PROJECT_NAME..."
        
        # Pull latest images
        docker-compose -f "$COMPOSE_FILE" pull
        
        # Rebuild and restart
        docker-compose -f "$COMPOSE_FILE" build --parallel
        docker-compose -f "$COMPOSE_FILE" restart
        
        print_success "Update completed"
        ;;
    "monitoring")
        print_header
        print_status "Starting monitoring services..."
        docker-compose -f "$COMPOSE_FILE" --profile monitoring up -d prometheus grafana
        print_success "Monitoring services started"
        print_info "Access Grafana at http://localhost:3000 (admin/${GRAFANA_PASSWORD:-admin})"
        ;;
    "help"|"--help"|"-h")
        print_header
        echo "PowerPy Phase 3 Startup Script"
        echo
        echo "Usage: $0 [COMMAND]"
        echo
        echo "Commands:"
        echo "  start       - Start all services (default)"
        echo "  stop        - Stop all services"
        echo "  restart     - Restart all services"
        echo "  status      - Show service status"
        echo "  logs        - Show service logs (optional service name)"
        echo "  clean       - Remove all containers and data"
        echo "  backup      - Create backup"
        echo "  update      - Update to latest version"
        echo "  monitoring  - Start monitoring services"
        echo "  help        - Show this help message"
        echo
        ;;
    *)
        if [ $# -eq 0 ]; then
            # Default to start
            exec "$0" start
        else
            print_error "Unknown command: $1"
            exec "$0" help
        fi
        ;;
esac