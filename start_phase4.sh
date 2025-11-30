#!/bin/bash

# PowerPy Phase 4 - Production Startup Script
# Enterprise-grade deployment with all Phase 4 features

set -e  # Exit on any error

# Configuration
COMPOSE_FILE="docker-compose.phase4.yml"
ENV_FILE=".env"
LOG_DIR="./logs"
DATA_DIR="./data"
BACKUP_DIR="./backups"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Print banner
print_banner() {
    echo -e "${BLUE}"
    cat << 'EOF'
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║              🚀 PowerPy Phase 4 - Enterprise BI              ║
    ║                                                              ║
    ║    Advanced Analytics • Real-time Collaboration             ║
    ║    Enterprise Security • Mobile PWA • High Performance     ║
    ║                                                              ║
    ║                  Production Deployment                      ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
EOF
    echo -e "${NC}"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check available disk space (minimum 10GB)
    available_space=$(df . | awk 'NR==2 {print $4}')
    if [ $available_space -lt 10485760 ]; then  # 10GB in KB
        log_warning "Less than 10GB disk space available. PowerPy Phase 4 may require more space."
    fi
    
    # Check memory (minimum 4GB recommended)
    total_memory=$(free -m | awk 'NR==2{print $2}')
    if [ $total_memory -lt 4096 ]; then
        log_warning "Less than 4GB RAM available. Performance may be affected."
    fi
    
    log_success "Prerequisites check completed"
}

# Create necessary directories
create_directories() {
    log_info "Creating necessary directories..."
    
    mkdir -p "$LOG_DIR"
    mkdir -p "$DATA_DIR"
    mkdir -p "$BACKUP_DIR"
    mkdir -p "./nginx/ssl"
    mkdir -p "./static"
    mkdir -p "./plugins"
    mkdir -p "./uploads"
    mkdir -p "./cache"
    mkdir -p "./user_data"
    mkdir -p "./monitoring/grafana/provisioning"
    mkdir -p "./monitoring/grafana/dashboards"
    mkdir -p "./pgadmin"
    mkdir -p "./init-scripts"
    mkdir -p "./logging"
    
    log_success "Directories created"
}

# Generate environment file
generate_env_file() {
    if [ ! -f "$ENV_FILE" ]; then
        log_info "Generating environment configuration file..."
        
        cat > "$ENV_FILE" << 'EOF'
# PowerPy Phase 4 - Environment Configuration

# Application Configuration
APP_NAME=PowerPy
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=powerpy_secret_key_change_in_production_$(date +%s)
JWT_SECRET_KEY=powerpy_jwt_secret_change_in_production_$(date +%s)

# Database Configuration
POSTGRES_PASSWORD=powerpy_secure_password_$(date +%s)
DATABASE_URL=postgresql://powerpy:powerpy_secure_password_$(date +%s)@postgres:5432/powerpy

# Redis Configuration
REDIS_PASSWORD=powerpy_redis_password_$(date +%s)

# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
EMAILS_FROM_EMAIL=alerts@powerpy.com
EMAILS_FROM_NAME=PowerPy

# Monitoring Configuration
GRAFANA_USER=admin
GRAFANA_PASSWORD=powerpy_grafana_$(date +%s)

# Database Administration
PGADMIN_EMAIL=admin@powerpy.com
PGADMIN_PASSWORD=powerpy_pgadmin_$(date +%s)

# Redis Administration
REDIS_ADMIN_USER=admin
REDIS_ADMIN_PASSWORD=powerpy_redis_$(date +%s)

# Task Monitoring
FLOWER_USER=admin
FLOWER_PASSWORD=powerpy_flower_$(date +%s)

# File Storage
MINIO_ACCESS_KEY=powerpy_minio_$(date +%s)
MINIO_SECRET_KEY=powerpy_minio_secret_$(date +%s)

# Message Queue
RABBITMQ_USER=powerpy
RABBITMQ_PASSWORD=powerpy_rabbitmq_$(date +%s)

# Security Configuration
ENCRYPTION_MASTER_KEY=$(openssl rand -base64 32)

# API Configuration
API_RATE_LIMIT_ENABLED=true
API_KEY_ROTATION_DAYS=90

# Performance Configuration
PERFORMANCE_CACHE_SIZE=1000
BACKGROUND_WORKERS=4

# Mobile & PWA Configuration
MOBILE_PWA_ENABLED=true
THEME_COLOR=#007bff

# Analytics Configuration
ANALYTICS_ENGINE_ENABLED=true
ML_MODEL_CACHE_SIZE=100

# Collaboration Configuration
COLLABORATION_WS_PORT=8765
REAL_TIME_SYNC_ENABLED=true

# Plugin System Configuration
PLUGIN_SYSTEM_ENABLED=true
CUSTOM_PLUGIN_PATH=/app/plugins

# Enterprise Security Configuration
AUDIT_LOG_ENABLED=true
COMPLIANCE_FRAMEWORKS=gdpr,sox,hipaa,soc2
DATA_CLASSIFICATION_ENABLED=true

# Backup Configuration
BACKUP_RETENTION_DAYS=30
BACKUP_COMPRESSION=true
EOF

        log_warning "Environment file generated with default values"
        log_warning "Please review and update $ENV_FILE with your actual configuration"
    else
        log_info "Environment file already exists"
    fi
}

# Generate SSL certificates (self-signed for development)
generate_ssl_certs() {
    if [ ! -f "./nginx/ssl/cert.pem" ] || [ ! -f "./nginx/ssl/key.pem" ]; then
        log_info "Generating self-signed SSL certificates..."
        
        openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout ./nginx/ssl/key.pem \
            -out ./nginx/ssl/cert.pem \
            -subj "/C=US/ST=State/L=City/O=Organization/OU=OrgUnit/CN=powerpy.local"
        
        log_success "SSL certificates generated"
    else
        log_info "SSL certificates already exist"
    fi
}

# Generate nginx configuration
generate_nginx_config() {
    if [ ! -f "./nginx/nginx.conf" ]; then
        log_info "Generating Nginx configuration..."
        
        cat > "./nginx/nginx.conf" << 'EOF'
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
    use epoll;
    multi_accept on;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # Logging
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';
    
    access_log /var/log/nginx/access.log main;

    # Performance
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    client_max_body_size 100M;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript 
               application/javascript application/xml+rss 
               application/json application/xml;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=100r/s;
    limit_req_zone $binary_remote_addr zone=general:10m rate=10r/s;

    # Upstream servers
    upstream backend {
        server backend:8000;
        keepalive 32;
    }

    upstream frontend {
        server frontend:8501;
        keepalive 16;
    }

    upstream collaboration {
        server collaboration-server:8765;
    }

    upstream api_gateway {
        server api-gateway:8080;
    }

    # HTTP to HTTPS redirect
    server {
        listen 80;
        server_name _;
        return 301 https://$server_name$request_uri;
    }

    # Main HTTPS server
    server {
        listen 443 ssl http2;
        server_name _;

        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;

        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
        ssl_prefer_server_ciphers off;
        ssl_session_cache shared:SSL:10m;
        ssl_session_timeout 10m;

        # Security headers
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

        # API endpoints
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://api_gateway;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # WebSocket for collaboration
        location /ws/ {
            limit_req zone=general burst=10 nodelay;
            proxy_pass http://collaboration;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Frontend (Streamlit)
        location / {
            limit_req zone=general burst=10 nodelay;
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_redirect off;
            
            # WebSocket support for Streamlit
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }

        # Static files
        location /static/ {
            alias /var/www/static/;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        # Health check
        location /health {
            access_log off;
            return 200 "healthy\n";
            add_header Content-Type text/plain;
        }
    }
}
EOF

        log_success "Nginx configuration generated"
    else
        log_info "Nginx configuration already exists"
    fi
}

# Generate monitoring configuration
generate_monitoring_config() {
    log_info "Generating monitoring configuration..."
    
    # Prometheus configuration
    cat > "./monitoring/prometheus.yml" << 'EOF'
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  # - "first_rules.yml"
  # - "second_rules.yml"

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'powerpy-backend'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/metrics'
    scrape_interval: 30s

  - job_name: 'powerpy-frontend'
    static_configs:
      - targets: ['frontend:8501']
    metrics_path: '/_stcore/metrics'
    scrape_interval: 60s

  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']
    scrape_interval: 30s

  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:5432']
    scrape_interval: 60s

  - job_name: 'nginx'
    static_configs:
      - targets: ['nginx:80']
    scrape_interval: 30s

  - job_name: 'api-gateway'
    static_configs:
      - targets: ['api-gateway:8080']
    scrape_interval: 30s

  - job_name: 'collaboration-server'
    static_configs:
      - targets: ['collaboration-server:8765']
    scrape_interval: 30s

  - job_name: 'celery-worker'
    static_configs:
      - targets: ['celery-worker:5555']
    scrape_interval: 60s
EOF

    # Create Grafana provisioning directories
    mkdir -p "./monitoring/grafana/provisioning/datasources"
    mkdir -p "./monitoring/grafana/provisioning/dashboards"
    
    # Grafana datasource configuration
    cat > "./monitoring/grafana/provisioning/datasources/prometheus.yml" << 'EOF'
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    editable: true
EOF

    log_success "Monitoring configuration generated"
}

# Pull Docker images
pull_images() {
    log_info "Pulling Docker images..."
    docker-compose -f "$COMPOSE_FILE" pull --ignore-pull-failures
    log_success "Docker images pulled"
}

# Build custom images
build_images() {
    log_info "Building custom Docker images..."
    
    # Build backend image
    if [ -f "Dockerfile.phase4.backend" ]; then
        log_info "Building backend image..."
        docker build -f Dockerfile.phase4.backend -t powerpy-backend:phase4 .
    fi
    
    # Build frontend image
    if [ -f "Dockerfile.phase4.frontend" ]; then
        log_info "Building frontend image..."
        docker build -f Dockerfile.phase4.frontend -t powerpy-frontend:phase4 .
    fi
    
    # Build collaboration server image
    if [ -f "Dockerfile.phase4.collaboration" ]; then
        log_info "Building collaboration server image..."
        docker build -f Dockerfile.phase4.collaboration -t powerpy-collaboration:phase4 .
    fi
    
    # Build API gateway image
    if [ -f "Dockerfile.phase4.api-gateway" ]; then
        log_info "Building API gateway image..."
        docker build -f Dockerfile.phase4.api-gateway -t powerpy-api-gateway:phase4 .
    fi
    
    # Build Celery image
    if [ -f "Dockerfile.phase4.celery" ]; then
        log_info "Building Celery image..."
        docker build -f Dockerfile.phase4.celery -t powerpy-celery:phase4 .
    fi
    
    log_success "Custom images built"
}

# Start the services
start_services() {
    log_info "Starting PowerPy Phase 4 services..."
    
    # Start core services first
    docker-compose -f "$COMPOSE_FILE" up -d postgres redis
    
    log_info "Waiting for database and cache to be ready..."
    sleep 30
    
    # Start additional services
    docker-compose -f "$COMPOSE_FILE" up -d
    
    log_success "All services started"
}

# Wait for services to be healthy
wait_for_services() {
    log_info "Waiting for services to be healthy..."
    
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        log_info "Health check attempt $attempt/$max_attempts"
        
        # Check if services are responding
        if curl -f -s http://localhost:8000/health > /dev/null 2>&1 && \
           curl -f -s http://localhost:8501/health > /dev/null 2>&1 && \
           curl -f -s http://localhost:8765/health > /dev/null 2>&1; then
            log_success "All services are healthy!"
            return 0
        fi
        
        sleep 10
        attempt=$((attempt + 1))
    done
    
    log_error "Some services failed to start properly"
    return 1
}

# Display service status
show_status() {
    log_info "Service status:"
    docker-compose -f "$COMPOSE_FILE" ps
    
    echo
    log_info "Access URLs:"
    echo "  🌐 Frontend (Streamlit):        https://localhost:8501"
    echo "  🔧 Backend API:                https://localhost:8000"
    echo "  🤝 Collaboration Server:       ws://localhost:8765"
    echo "  🔌 API Gateway:                https://localhost:8080"
    echo
    echo "  📊 Monitoring:"
    echo "    • Grafana Dashboard:         http://localhost:3000"
    echo "    • Prometheus Metrics:        http://localhost:9090"
    echo "    • Kibana Logs:               http://localhost:5601"
    echo
    echo "  🛠️  Administration:"
    echo "    • pgAdmin:                   http://localhost:5050"
    echo "    • Redis Commander:           http://localhost:8081"
    echo "    • RabbitMQ Management:       http://localhost:15672"
    echo "    • MinIO Console:             http://localhost:9001"
    echo "    • Celery Flower:             http://localhost:5555"
    echo
}

# Show logs
show_logs() {
    local service="${1:-}"
    
    if [ -n "$service" ]; then
        log_info "Showing logs for $service..."
        docker-compose -f "$COMPOSE_FILE" logs -f "$service"
    else
        log_info "Showing logs for all services..."
        docker-compose -f "$COMPOSE_FILE" logs -f
    fi
}

# Create backup
create_backup() {
    local backup_name="powerpy_backup_$(date +%Y%m%d_%H%M%S)"
    log_info "Creating backup: $backup_name"
    
    # Create backup directory
    local backup_path="$BACKUP_DIR/$backup_name"
    mkdir -p "$backup_path"
    
    # Backup databases
    docker exec powerpy_postgres_phase4 pg_dump -U powerpy powerpy > "$backup_path/postgres_backup.sql"
    
    # Backup Redis data
    docker exec powerpy_redis_phase4 redis-cli BGSAVE
    sleep 5
    docker cp powerpy_redis_phase4:/data/dump.rdb "$backup_path/redis_backup.rdb"
    
    # Backup volumes
    docker run --rm -v powerpy_postgres_data_phase4:/data -v "$backup_path:/backup" alpine tar czf /backup/postgres_volume.tar.gz -C /data .
    docker run --rm -v powerpy_redis_data_phase4:/data -v "$backup_path:/backup" alpine tar czf /backup/redis_volume.tar.gz -C /data .
    
    # Compress backup
    cd "$BACKUP_DIR"
    tar czf "${backup_name}.tar.gz" "$backup_name"
    rm -rf "$backup_name"
    
    log_success "Backup created: $BACKUP_DIR/${backup_name}.tar.gz"
}

# Restore from backup
restore_backup() {
    local backup_file="$1"
    
    if [ -z "$backup_file" ] || [ ! -f "$backup_file" ]; then
        log_error "Please provide a valid backup file path"
        return 1
    fi
    
    log_warning "This will stop all services and restore from backup. Continue? (y/N)"
    read -r confirm
    
    if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
        log_info "Restore cancelled"
        return 0
    fi
    
    # Stop services
    log_info "Stopping services..."
    docker-compose -f "$COMPOSE_FILE" down
    
    # Extract backup
    local temp_dir=$(mktemp -d)
    tar xzf "$backup_file" -C "$temp_dir"
    
    # Restore databases
    log_info "Restoring PostgreSQL..."
    docker run --rm -v powerpy_postgres_data_phase4:/var/lib/postgresql/data -v "$temp_dir":/backup alpine sh -c "cd /var/lib/postgresql/data && tar xzf /backup/postgres_volume.tar.gz"
    
    # Restore Redis
    log_info "Restoring Redis..."
    docker run --rm -v powerpy_redis_data_phase4:/data -v "$temp_dir":/backup alpine sh -c "cd /data && tar xzf /backup/redis_volume.tar.gz"
    
    # Cleanup
    rm -rf "$temp_dir"
    
    # Start services
    log_info "Starting services..."
    docker-compose -f "$COMPOSE_FILE" up -d
    
    log_success "Restore completed"
}

# Cleanup
cleanup() {
    log_info "Cleaning up..."
    
    # Stop services
    docker-compose -f "$COMPOSE_FILE" down
    
    # Remove orphaned containers
    docker container prune -f
    
    # Remove unused images
    docker image prune -f
    
    log_success "Cleanup completed"
}

# Show help
show_help() {
    cat << 'EOF'
PowerPy Phase 4 - Production Startup Script

Usage: ./start_phase4.sh [COMMAND]

Commands:
  start          Start all services
  stop           Stop all services
  restart        Restart all services
  status         Show service status
  logs [service] Show logs (optionally for specific service)
  health         Check service health
  backup         Create backup
  restore FILE   Restore from backup file
  update         Update and rebuild services
  cleanup        Clean up containers and images
  help           Show this help message

Environment:
  ENV_FILE       Environment configuration file (.env)
  COMPOSE_FILE   Docker Compose file (docker-compose.phase4.yml)

Examples:
  ./start_phase4.sh start
  ./start_phase4.sh logs backend
  ./start_phase4.sh backup
  ./start_phase4.sh restore backups/powerpy_backup_20241129_143022.tar.gz

For more information, visit: https://github.com/powerpy/powerpy
EOF
}

# Main function
main() {
    print_banner
    
    case "${1:-start}" in
        "start")
            check_prerequisites
            create_directories
            generate_env_file
            generate_ssl_certs
            generate_nginx_config
            generate_monitoring_config
            pull_images
            build_images
            start_services
            wait_for_services
            show_status
            log_success "PowerPy Phase 4 started successfully!"
            ;;
        "stop")
            log_info "Stopping PowerPy Phase 4..."
            docker-compose -f "$COMPOSE_FILE" stop
            log_success "PowerPy Phase 4 stopped"
            ;;
        "restart")
            log_info "Restarting PowerPy Phase 4..."
            docker-compose -f "$COMPOSE_FILE" restart
            wait_for_services
            show_status
            log_success "PowerPy Phase 4 restarted"
            ;;
        "status")
            show_status
            ;;
        "logs")
            show_logs "$2"
            ;;
        "health")
            wait_for_services
            ;;
        "backup")
            create_backup
            ;;
        "restore")
            if [ -z "$2" ]; then
                log_error "Please provide backup file path"
                exit 1
            fi
            restore_backup "$2"
            ;;
        "update")
            log_info "Updating PowerPy Phase 4..."
            docker-compose -f "$COMPOSE_FILE" pull
            build_images
            docker-compose -f "$COMPOSE_FILE" up -d
            wait_for_services
            log_success "PowerPy Phase 4 updated"
            ;;
        "cleanup")
            cleanup
            ;;
        "help"|"-h"|"--help")
            show_help
            ;;
        *)
            log_error "Unknown command: $1"
            show_help
            exit 1
            ;;
    esac
}

# Check if script is being sourced or executed
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi