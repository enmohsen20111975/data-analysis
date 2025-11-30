#!/bin/bash

# PowerPy Phase 5: Enterprise Advanced Features - Production Startup Script
# Comprehensive deployment script for enterprise-grade BI platform

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

# Script configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_NAME="PowerPy Phase 5"
COMPOSE_FILE="docker-compose.phase5.yml"
ENV_FILE=".env"

# Display banner
show_banner() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════════════════╗"
    echo "║                                                                          ║"
    echo "║                  🚀 PowerPy Phase 5 - Enterprise Advanced 🚀             ║"
    echo "║                                                                          ║"
    echo "║         Business Intelligence Platform with AI, Governance &            ║"
    echo "║                    Enterprise Integrations                               ║"
    echo "║                                                                          ║"
    echo "╚══════════════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# Check prerequisites
check_prerequisites() {
    log "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        error "Docker is not installed. Please install Docker first."
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        error "Docker Compose is not installed. Please install Docker Compose first."
    fi
    
    # Check system resources
    memory_available=$(free -m | awk 'NR==2{printf "%.0f", $7}')
    if [ "$memory_available" -lt 8192 ]; then
        warn "Available memory is less than 8GB. Performance may be affected."
    fi
    
    disk_available=$(df -BG . | awk 'NR==2 {print $4}' | sed 's/G//')
    if [ "$disk_available" -lt 50 ]; then
        warn "Available disk space is less than 50GB. Consider cleanup."
    fi
    
    log "Prerequisites check completed"
}

# Load environment variables
load_environment() {
    log "Loading environment configuration..."
    
    if [ ! -f "$ENV_FILE" ]; then
        warn "Environment file $ENV_FILE not found. Creating default configuration..."
        create_default_env
    fi
    
    source "$ENV_FILE"
    log "Environment configuration loaded"
}

# Create default environment file
create_default_env() {
    log "Creating default environment configuration..."
    
    cat > "$ENV_FILE" << 'EOF'
# PowerPy Phase 5 - Enterprise Advanced Features Environment Configuration

# Database Configuration
POSTGRES_PASSWORD=powerpy_secure_password_2024_change_me
POSTGRES_USER=powerpy_user
POSTGRES_DB=powerpy_phase5

# Redis Configuration
REDIS_PASSWORD=powerpy_redis_password_2024_change_me

# Message Broker (RabbitMQ)
RABBITMQ_USER=powerpy
RABBITMQ_PASSWORD=powerpy_rabbitmq_password_2024_change_me

# Security Configuration
JWT_SECRET=powerpy_jwt_secret_key_2024_change_me_super_secret
SECRET_KEY=powerpy_secret_key_2024_change_me_super_secret
ENCRYPTION_KEY=powerpy_encryption_key_2024_change_me

# Application Environment
ENVIRONMENT=production

# Monitoring
GRAFANA_PASSWORD=admin123_change_me

# MinIO (Data Lake)
MINIO_ROOT_USER=powerpy
MINIO_ROOT_PASSWORD=powerpy_minio_password_2024_change_me

# Cloud Provider Credentials (Optional)
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_DEFAULT_REGION=us-east-1

AZURE_STORAGE_ACCOUNT=
AZURE_STORAGE_KEY=

GCP_SERVICE_ACCOUNT_KEY=

# AI/ML API Keys (Optional)
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

# GPU Configuration (Optional)
CUDA_VISIBLE_DEVICES=
EOF
    
    warn "Default environment file created. Please update sensitive values before production deployment!"
}

# Validate environment
validate_environment() {
    log "Validating environment configuration..."
    
    required_vars=(
        "POSTGRES_PASSWORD"
        "JWT_SECRET"
        "SECRET_KEY"
    )
    
    for var in "${required_vars[@]}"; do
        if [ -z "${!var}" ]; then
            error "Required environment variable $var is not set"
        fi
    done
    
    log "Environment validation completed"
}

# Create necessary directories
create_directories() {
    log "Creating necessary directories..."
    
    directories=(
        "logs"
        "backups"
        "data_governance"
        "enterprise_integrations"
        "distributed_cache"
        "security_audit"
        "ml_models"
        "ssl"
        "monitoring"
        "monitoring/grafana"
        "monitoring/grafana/dashboards"
        "monitoring/grafana/datasources"
        "monitoring/prometheus"
        "monitoring/logstash"
        "nginx/conf.d"
        "api_gateway_logs"
        "security_logs"
        "ml_logs"
        "integration_configs"
        "spark_configs"
        "backup_scripts"
    )
    
    for dir in "${directories[@]}"; do
        mkdir -p "$dir"
        chmod 755 "$dir"
    done
    
    log "Directory structure created"
}

# Setup SSL certificates
setup_ssl() {
    log "Setting up SSL certificates..."
    
    ssl_dir="ssl"
    cert_file="$ssl_dir/powerpy.crt"
    key_file="$ssl_dir/powerpy.key"
    
    if [ ! -f "$cert_file" ] || [ ! -f "$key_file" ]; then
        warn "SSL certificates not found. Generating self-signed certificates..."
        
        openssl req -x509 -newkey rsa:4096 -keyout "$key_file" -out "$cert_file" -days 365 -nodes \
            -subj "/C=US/ST=State/L=City/O=PowerPy/OU=IT/CN=localhost" 2>/dev/null || {
            error "Failed to generate SSL certificates"
        }
        
        chmod 600 "$key_file"
        chmod 644 "$cert_file"
        
        warn "Self-signed SSL certificates generated. Replace with proper certificates for production!"
    else
        log "SSL certificates found"
    fi
}

# Initialize databases
initialize_databases() {
    log "Initializing databases..."
    
    # Wait for PostgreSQL to be ready
    log "Waiting for PostgreSQL to be ready..."
    timeout=60
    while ! docker-compose exec -T postgresql pg_isready -U powerpy_user -d powerpy_phase5 2>/dev/null; do
        sleep 5
        timeout=$((timeout - 5))
        if [ $timeout -eq 0 ]; then
            error "PostgreSQL failed to start within timeout"
        fi
    done
    
    # Initialize data governance database
    if [ -f "data_governance_mdm.py" ]; then
        log "Initializing data governance database..."
        docker-compose exec powerpy_phase5_main python -c "from data_governance_mdm import init_governance_database; init_governance_database()"
    fi
    
    log "Database initialization completed"
}

# Setup monitoring configuration
setup_monitoring() {
    log "Setting up monitoring configuration..."
    
    # Prometheus configuration
    if [ ! -f "monitoring/prometheus.yml" ]; then
        cat > "monitoring/prometheus.yml" << 'EOF'
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files: []

scrape_configs:
  - job_name: 'powerpy_main'
    static_configs:
      - targets: ['powerpy_phase5_main:8501']

  - job_name: 'powerpy_api'
    static_configs:
      - targets: ['powerpy_phase5_api:8000']

  - job_name: 'postgresql'
    static_configs:
      - targets: ['postgresql:5432']

  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']

  - job_name: 'rabbitmq'
    static_configs:
      - targets: ['rabbitmq:15672']
EOF
    fi
    
    # Grafana data sources
    mkdir -p monitoring/grafana/datasources
    cat > monitoring/grafana/datasources/prometheus.yml << 'EOF'
apiVersion: 1
datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
EOF
    
    # Grafana dashboards provisioning
    mkdir -p monitoring/grafana/dashboards
    cat > monitoring/grafana/dashboards/dashboard.yml << 'EOF'
apiVersion: 1
providers:
  - name: 'PowerPy Dashboards'
    orgId: 1
    folder: 'PowerPy'
    type: file
    disableDeletion: false
    editable: true
    options:
      path: /etc/grafana/provisioning/dashboards
EOF
    
    log "Monitoring configuration completed"
}

# Setup nginx configuration
setup_nginx() {
    log "Setting up Nginx configuration..."
    
    # Main nginx configuration
    if [ ! -f "nginx/nginx.conf" ]; then
        cat > nginx/nginx.conf << 'EOF'
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';
    
    access_log /var/log/nginx/access.log main;
    
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_proxied expired no-cache no-store private must-revalidate auth;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/json
        application/javascript
        application/xml+rss
        application/atom+xml
        image/svg+xml;
    
    include /etc/nginx/conf.d/*.conf;
}
EOF
    fi
    
    # Site configuration
    mkdir -p nginx/conf.d
    cat > nginx/conf.d/powerpy.conf << 'EOF'
# PowerPy Phase 5 - Main Application
server {
    listen 80;
    server_name localhost;
    
    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=login:10m rate=1r/s;
    
    # Main Streamlit app
    location / {
        proxy_pass http://powerpy_phase5_main:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 86400;
    }
    
    # API endpoints
    location /api/ {
        limit_req zone=api burst=20 nodelay;
        proxy_pass http://powerpy_phase5_api:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Mobile app backend
    location /mobile/ {
        proxy_pass http://powerpy_phase5_api:8000/mobile/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Health check
    location /health {
        access_log off;
        return 200 "healthy\n";
        add_header Content-Type text/plain;
    }
}

# HTTPS configuration (when certificates are available)
server {
    listen 443 ssl http2;
    server_name localhost;
    
    ssl_certificate /etc/nginx/ssl/powerpy.crt;
    ssl_certificate_key /etc/nginx/ssl/powerpy.key;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    # Same location blocks as HTTP
    include /etc/nginx/conf.d/powerpy.conf;
}
EOF
    
    log "Nginx configuration completed"
}

# Start services
start_services() {
    log "Starting PowerPy Phase 5 services..."
    
    # Build and start services
    docker-compose -f "$COMPOSE_FILE" build --no-cache
    
    # Start core services first
    log "Starting core database services..."
    docker-compose -f "$COMPOSE_FILE" up -d postgresql redis rabbitmq
    
    # Wait for databases
    log "Waiting for core services to be ready..."
    sleep 30
    
    # Start all services
    log "Starting all services..."
    docker-compose -f "$COMPOSE_FILE" up -d
    
    log "Services startup initiated"
}

# Health checks
health_checks() {
    log "Performing health checks..."
    
    services=(
        "postgresql:5432"
        "redis:6379"
        "powerpy_phase5_main:8501"
        "powerpy_phase5_api:8000"
        "powerpy_phase5_distributed:8080"
        "prometheus:9090"
        "grafana:3000"
    )
    
    for service in "${services[@]}"; do
        service_name=$(echo "$service" | cut -d: -f1)
        port=$(echo "$service" | cut -d: -f2)
        
        log "Checking $service_name..."
        timeout=60
        while ! nc -z localhost "$port" 2>/dev/null; do
            sleep 5
            timeout=$((timeout - 5))
            if [ $timeout -eq 0 ]; then
                warn "$service_name health check failed"
                continue 2
            fi
        done
        log "$service_name is healthy"
    done
    
    log "Health checks completed"
}

# Show service status
show_status() {
    log "PowerPy Phase 5 services status:"
    echo ""
    docker-compose -f "$COMPOSE_FILE" ps
    echo ""
    
    log "Service URLs:"
    echo "• Main Application: http://localhost:8501"
    echo "• API Gateway: http://localhost:8000"
    echo "• Grafana Monitoring: http://localhost:3000 (admin/admin123)"
    echo "• Prometheus: http://localhost:9090"
    echo "• Elasticsearch: http://localhost:9200"
    echo "• Kibana: http://localhost:5601"
    echo "• RabbitMQ Management: http://localhost:15672"
    echo "• MinIO Console: http://localhost:9001"
    echo ""
    
    log "To view logs: docker-compose -f $COMPOSE_FILE logs -f [service_name]"
    log "To stop services: docker-compose -f $COMPOSE_FILE down"
    log "To restart services: docker-compose -f $COMPOSE_FILE restart"
}

# Main execution
main() {
    show_banner
    
    # Change to script directory
    cd "$SCRIPT_DIR"
    
    # Check if running with proper permissions
    if [ "$EUID" -eq 0 ]; then
        warn "Running as root. Consider running as a regular user with docker group access."
    fi
    
    case "${1:-start}" in
        "start")
            log "Starting $PROJECT_NAME deployment..."
            check_prerequisites
            load_environment
            validate_environment
            create_directories
            setup_ssl
            setup_monitoring
            setup_nginx
            initialize_databases
            start_services
            health_checks
            show_status
            log "$PROJECT_NAME deployment completed successfully! 🎉"
            ;;
        "stop")
            log "Stopping $PROJECT_NAME services..."
            docker-compose -f "$COMPOSE_FILE" down
            log "Services stopped"
            ;;
        "restart")
            log "Restarting $PROJECT_NAME services..."
            docker-compose -f "$COMPOSE_FILE" restart
            health_checks
            show_status
            log "Services restarted"
            ;;
        "logs")
            if [ -n "$2" ]; then
                docker-compose -f "$COMPOSE_FILE" logs -f "$2"
            else
                docker-compose -f "$COMPOSE_FILE" logs -f
            fi
            ;;
        "status")
            show_status
            ;;
        "clean")
            log "Cleaning up $PROJECT_NAME deployment..."
            docker-compose -f "$COMPOSE_FILE" down -v
            docker system prune -f
            log "Cleanup completed"
            ;;
        "backup")
            log "Creating backup..."
            backup_scripts/backup.sh
            ;;
        *)
            echo "Usage: $0 {start|stop|restart|logs|status|clean|backup}"
            echo ""
            echo "Commands:"
            echo "  start   - Start the complete PowerPy Phase 5 deployment"
            echo "  stop    - Stop all services"
            echo "  restart - Restart all services"
            echo "  logs    - Show logs (optional: specify service name)"
            echo "  status  - Show service status"
            echo "  clean   - Stop services and clean up volumes"
            echo "  backup  - Create backup"
            exit 1
            ;;
    esac
}

# Error handling
trap 'error "Script failed at line $LINENO"' ERR

# Run main function
main "$@"