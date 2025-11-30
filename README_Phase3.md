# PowerPy Phase 3 - Complete Documentation

## 🚀 Overview

PowerPy Phase 3 transforms the application into a **production-ready, multi-tenant Business Intelligence platform** with enterprise-grade security, user management, and scalability features. This phase adds comprehensive authentication, role-based access control, API development, and deployment infrastructure.

### Key Features Added in Phase 3

- **🔐 Enterprise Authentication System**
  - JWT-based authentication with refresh tokens
  - Multi-tenant architecture with domain-based routing
  - Role-based access control (Admin, Analyst, Viewer, API User)
  - User registration and profile management
  - API key generation and management

- **🔒 Security & Compliance**
  - Password hashing with bcrypt
  - Session management with Redis
  - Rate limiting and API protection
  - CORS configuration for web security
  - Secure API key authentication

- **🌐 RESTful API Backend**
  - FastAPI-based backend with automatic documentation
  - Complete CRUD operations for all resources
  - Query execution engine with VQL support
  - File upload and dataset management APIs
  - Health monitoring and status endpoints

- **👥 Multi-Tenancy Support**
  - Domain-based tenant isolation
  - Tenant-specific resource limits
  - Subscription plan management
  - User management within tenants
  - Shared vs. private resources

- **📊 Advanced Analytics**
  - Tenant usage analytics
  - Resource utilization tracking
  - Performance monitoring integration
  - Usage statistics and reporting

- **🐳 Production Deployment**
  - Docker Compose multi-service deployment
  - PostgreSQL and Redis integration
  - Nginx reverse proxy with SSL support
  - Prometheus and Grafana monitoring
  - Automated startup and management scripts

---

## 🏗️ Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   PowerPy Phase 3 Architecture           │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │  Frontend   │    │   Backend   │    │    Web      │  │
│  │  Streamlit  │◄──►│   FastAPI   │◄──►│   Nginx     │  │
│  │   :8501     │    │   :8000     │    │  80/443     │  │
│  └─────────────┘    └─────────────┘    └─────────────┘  │
│         │                   │                   │        │
│         └───────────────────┼───────────────────┘        │
│                             │                            │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │ PostgreSQL  │    │   Redis     │    │ Monitoring  │  │
│  │ Database    │    │   Cache     │    │  Prometheus │  │
│  │   :5432     │    │   :6379     │    │  Grafana    │  │
│  └─────────────┘    └─────────────┘    └─────────────┘  │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │           Shared Storage & Data                    │ │
│  │  - Datasets  - Dashboards  - Visualizations       │ │
│  │  - Queries   - Logs       - Backups               │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### Multi-Tenancy Model

```
┌─────────────────────────────────────────────────────────┐
│                    Tenant Isolation Model               │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │  Tenant A   │    │  Tenant B   │    │  Tenant C   │  │
│  │ Domain: a.com│   │Domain: b.com│   │Domain: c.com│  │
│  │             │    │             │    │             │  │
│  │ Users: 10   │    │ Users: 5    │    │ Users: 3    │  │
│  │ Data: A-*   │    │ Data: B-*   │    │ Data: C-*   │  │
│  └─────────────┘    └─────────────┘    └─────────────┘  │
│          │                 │                 │          │
│          └─────────────────┼─────────────────┘          │
│                            │                            │
│              Shared Infrastructure Layer                │
│        ┌────────────────────────────────────┐         │
│        │  Database Pool  │  Cache Pool      │         │
│        │  Auth System    │  File Storage    │         │
│        └────────────────────────────────────┘         │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- **Docker & Docker Compose** (latest versions)
- **4GB+ RAM** recommended
- **10GB+ disk space** for data and containers
- **VPS or dedicated server** with Ubuntu 20.04+ or similar

### Installation Steps

1. **Clone and Setup**
   ```bash
   # Download the Phase 3 files
   cd /path/to/your/project
   
   # Copy environment template
   cp .env.template .env
   
   # Edit configuration
   nano .env
   ```

2. **Configure Environment**
   ```bash
   # Required: Generate secure passwords
   SECRET_KEY=$(openssl rand -base64 32)
   POSTGRES_PASSWORD=$(openssl rand -base64 16)
   REDIS_PASSWORD=$(openssl rand -base64 16)
   
   # Update .env file with your values
   DOMAIN_NAME=your-domain.com
   EMAIL settings for notifications
   ```

3. **Start Services**
   ```bash
   # Make scripts executable
   chmod +x start_phase3.sh stop_phase3.sh
   
   # Start all services
   ./start_phase3.sh start
   ```

4. **Access Application**
   - **Frontend**: http://your-server:8501
   - **API Documentation**: http://your-server:8000/docs
   - **Health Check**: http://your-server:8000/health

---

## 🔧 Configuration

### Environment Variables

Critical configuration in `.env`:

```bash
# Security (REQUIRED)
SECRET_KEY=your-super-secret-jwt-key
POSTGRES_PASSWORD=secure-database-password
REDIS_PASSWORD=secure-cache-password

# Domain Configuration
DOMAIN_NAME=your-domain.com
API_BASE_URL=https://api.your-domain.com
FRONTEND_URL=https://app.your-domain.com

# Database Settings
POSTGRES_DB=powerpy
POSTGRES_USER=powerpy_user

# Performance Settings
API_WORKERS=4
MAX_FILE_SIZE_MB=100
MAX_QUERY_TIME_SECONDS=60

# Monitoring
ENABLE_MONITORING=true
```

### Service Configuration

#### Backend (FastAPI)
- **Port**: 8000
- **Workers**: 4 (configurable)
- **Timeout**: 300 seconds
- **CORS**: Configurable origins

#### Frontend (Streamlit)
- **Port**: 8501
- **Server**: Headless mode
- **CORS**: Disabled for security

#### Database (PostgreSQL)
- **Port**: 5432
- **Version**: 15-alpine
- **Extensions**: JSON, UUID support

#### Cache (Redis)
- **Port**: 6379
- **Version**: 7-alpine
- **Authentication**: Password protected

---

## 🔐 Authentication System

### User Roles

| Role | Permissions | Use Case |
|------|-------------|----------|
| **Super Admin** | Full system access | System administration |
| **Tenant Admin** | Manage tenant resources | Company administrators |
| **Analyst** | Create content, view dashboards | Data analysts |
| **Viewer** | View dashboards only | Stakeholders |
| **API User** | API access only | Automated integrations |

### Authentication Flow

```
1. User Registration
   ├── Validate input
   ├── Create tenant (if first user)
   ├── Hash password
   ├── Generate API key
   └── Return tokens

2. User Login
   ├── Verify credentials
   ├── Check tenant domain
   ├── Create JWT tokens
   ├── Store session
   └── Return user data

3. API Access
   ├── Verify JWT token
   ├── Check tenant permissions
   ├── Rate limiting
   └── Execute request
```

### JWT Token Structure

```json
{
  "user_id": "uuid",
  "tenant_id": "uuid", 
  "role": "analyst",
  "exp": 1640995200,
  "type": "access"
}
```

---

## 📊 API Documentation

### Authentication Endpoints

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/auth/register` | POST | Register new user | No |
| `/auth/login` | POST | User login | No |
| `/auth/refresh` | POST | Refresh access token | Yes |
| `/auth/me` | GET | Get current user | Yes |
| `/auth/api-key` | POST | Generate API key | Yes |

### Dataset Management

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/datasets/upload` | POST | Upload dataset file | Yes |
| `/datasets` | GET | List datasets | Yes |
| `/datasets/{id}` | GET | Get dataset info | Yes |
| `/datasets/{id}` | DELETE | Delete dataset | Yes |

### Query & Visualization

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/queries/execute` | POST | Execute VQL query | Yes |
| `/visualizations/create` | POST | Create visualization | Yes |
| `/visualizations` | GET | List visualizations | Yes |
| `/dashboards/create` | POST | Create dashboard | Yes |
| `/dashboards` | GET | List dashboards | Yes |

### Example API Usage

```python
import requests

# Login
response = requests.post('http://localhost:8000/auth/login', json={
    'username': 'admin',
    'password': 'password',
    'tenant_domain': 'mycompany'
})

token = response.json()['tokens']['access_token']

# Upload dataset
headers = {'Authorization': f'Bearer {token}'}
files = {'file': open('data.csv', 'rb')}
metadata = {'name': 'Sales Data', 'visibility': 'private'}

response = requests.post(
    'http://localhost:8000/datasets/upload',
    files=files,
    data={'metadata': json.dumps(metadata)},
    headers=headers
)
```

---

## 👥 User Management

### Registration Process

1. **New Tenant Registration**
   ```
   User provides:
   - Username (unique within tenant)
   - Email address
   - Password (with complexity requirements)
   - Tenant name (for new organizations)
   - Tenant domain (subdomain)
   
   System creates:
   - New tenant with default limits
   - Admin user with TENANT_ADMIN role
   - API key for user
   - Default workspace
   ```

2. **User Login**
   ```
   Required:
   - Username or email
   - Password  
   - Tenant domain
   
   Returns:
   - Access token (30 min expiry)
   - Refresh token (7 day expiry)
   - User profile information
   - Tenant details
   ```

### Role-Based Access Control

#### Resource Permissions Matrix

| Resource | Super Admin | Tenant Admin | Analyst | Viewer | API User |
|----------|-------------|--------------|---------|--------|----------|
| **Users** | ✅ All | ✅ Tenant | ❌ None | ❌ None | ❌ None |
| **Datasets** | ✅ All | ✅ Tenant | ✅ Create/Read | ✅ Read | ✅ Read |
| **Visualizations** | ✅ All | ✅ Tenant | ✅ Create/Read | ✅ Read | ✅ Read |
| **Dashboards** | ✅ All | ✅ Tenant | ✅ Create/Read | ✅ Read | ✅ Read |
| **Queries** | ✅ All | ✅ Tenant | ✅ Execute | ❌ None | ✅ Execute |
| **System Config** | ✅ All | ❌ None | ❌ None | ❌ None | ❌ None |

---

## 🔧 Advanced Features

### Multi-Tenancy

#### Tenant Isolation
- **Data Isolation**: Each tenant's data is completely separate
- **Resource Limits**: Configurable limits per subscription plan
- **Domain Routing**: Automatic tenant detection via subdomain
- **Shared Resources**: Optional team-wide sharing within tenant

#### Subscription Plans

| Feature | Free | Pro | Enterprise |
|---------|------|-----|------------|
| **Users** | 10 | 50 | Unlimited |
| **Datasets** | 5 | 25 | Unlimited |
| **Dashboards** | 10 | 100 | Unlimited |
| **File Size** | 100MB | 1GB | 10GB |
| **API Rate** | 100/hour | 1000/hour | Unlimited |

### Performance Optimization

#### Query Performance
- **DuckDB**: In-memory OLAP queries for speed
- **Indexing**: Automatic column indexing for frequent queries
- **Caching**: Redis-based query result caching
- **Limits**: Configurable timeouts and row limits

#### Application Performance
- **Connection Pooling**: Database connection reuse
- **Async Operations**: Non-blocking I/O operations
- **Resource Limits**: Prevent resource exhaustion
- **Monitoring**: Real-time performance tracking

---

## 📈 Monitoring & Analytics

### Application Monitoring

#### Health Checks
```bash
# Backend health
curl http://localhost:8000/health

# Frontend health  
curl http://localhost:8501/_stcore/health

# Database connectivity
docker-compose exec postgres pg_isready -U powerpy_user

# Redis connectivity
docker-compose exec redis redis-cli ping
```

#### Metrics Collection
- **Request Metrics**: Response times, error rates
- **Resource Usage**: CPU, memory, disk usage
- **Database Metrics**: Query performance, connections
- **User Activity**: Login rates, feature usage

#### Grafana Dashboards
- **System Overview**: Resource usage across all services
- **API Performance**: Request metrics and trends
- **Database Health**: Connection pools, query performance
- **User Analytics**: Active users, feature adoption

---

## 🔄 Deployment Scenarios

### Production Deployment

#### VPS Deployment (Recommended)
```bash
# 1. Server Requirements
- Ubuntu 20.04+ or similar
- 4GB+ RAM
- 50GB+ SSD storage
- Public IP address

# 2. Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 3. Deploy application
git clone <repository>
cd powerpy-phase3
./start_phase3.sh start
```

#### Cloud Deployment Options

1. **AWS ECS/EKS**
   - Use provided Docker images
   - Configure load balancer
   - Set up RDS for PostgreSQL
   - Use ElastiCache for Redis

2. **Google Cloud Run**
   - Deploy as containerized services
   - Use Cloud SQL for database
   - Configure memory and CPU limits

3. **Azure Container Instances**
   - Multi-container deployment
   - Azure Database for PostgreSQL
   - Azure Cache for Redis

### SSL Configuration

#### Let's Encrypt (Recommended)
```bash
# Install Certbot
sudo apt install certbot

# Generate certificates
sudo certbot certonly --standalone -d your-domain.com

# Update nginx configuration
SSL_CERT_PATH=/etc/letsencrypt/live/your-domain.com/fullchain.pem
SSL_KEY_PATH=/etc/letsencrypt/live/your-domain.com/privkey.pem
```

#### Self-Signed Certificates (Development)
```bash
# Generate self-signed certificate
openssl req -x509 -newkey rsa:4096 -keyout ssl/key.pem -out ssl/cert.pem \
  -days 365 -nodes -subj "/C=US/ST=State/L=City/O=Organization/CN=your-domain.com"
```

---

## 🔧 Troubleshooting

### Common Issues

#### Service Won't Start
```bash
# Check logs
docker-compose -f docker-compose.phase3.yml logs backend

# Check port conflicts
netstat -tulpn | grep :8000

# Restart specific service
docker-compose -f docker-compose.phase3.yml restart backend
```

#### Database Connection Issues
```bash
# Check PostgreSQL status
docker-compose exec postgres pg_isready -U powerpy_user

# Check connection string
echo $DATABASE_URL

# Reset database
docker-compose -f docker-compose.phase3.yml down -v
docker-compose -f docker-compose.phase3.yml up -d postgres
```

#### Authentication Problems
```bash
# Check Redis connectivity
docker-compose exec redis redis-cli ping

# Verify JWT configuration
echo $SECRET_KEY

# Check user sessions
docker-compose exec redis redis-cli keys "*session*"
```

#### Performance Issues
```bash
# Check resource usage
docker stats

# Monitor query performance
docker-compose exec backend tail -f /workspace/logs/app.log

# Check disk space
df -h

# Monitor memory usage
free -h
```

### Debug Commands

```bash
# View all logs
./start_phase3.sh logs

# Check specific service
./start_phase3.sh logs backend

# Interactive container access
docker-compose -f docker-compose.phase3.yml exec backend bash

# Database access
docker-compose -f docker-compose.phase3.yml exec postgres psql -U powerpy_user powerpy

# Redis access
docker-compose -f docker-compose.phase3.yml exec redis redis-cli
```

---

## 📋 Maintenance

### Regular Maintenance Tasks

#### Daily
- Monitor service health
- Check error logs
- Verify backup completion

#### Weekly  
- Update security patches
- Review resource usage
- Analyze performance metrics

#### Monthly
- Update Docker images
- Security audit
- Capacity planning review
- User access review

### Backup Strategy

#### Database Backup
```bash
# Create manual backup
./start_phase3.sh backup

# Automated backup script
#!/bin/bash
timestamp=$(date +"%Y%m%d_%H%M%S")
docker-compose exec -T postgres pg_dump -U powerpy_user powerpy | \
  gzip > "backup_database_${timestamp}.sql.gz"
```

#### File Backup
```bash
# Backup datasets and configurations
tar -czf "backup_files_${timestamp}.tar.gz" data/ .env
```

### Scaling Considerations

#### Horizontal Scaling
- Load balancer for multiple backend instances
- Read replicas for database scaling
- Redis cluster for high availability

#### Vertical Scaling
- Increase server resources (CPU, RAM, Storage)
- Optimize Docker container resources
- Database connection pool tuning

---

## 🚀 Next Steps (Phase 4)

### Planned Features

- **Advanced Security**: 2FA, SSO integration, audit logging
- **Advanced Analytics**: Custom metrics, predictive analytics
- **Enhanced Visualizations**: More chart types, custom visualizations
- **Team Collaboration**: Real-time collaboration, comments, approvals
- **Mobile App**: Native mobile applications
- **API Marketplace**: Third-party integrations and plugins
- **AI/ML Features**: Automated insights, anomaly detection
- **Enterprise Features**: Single Sign-On, advanced compliance

### Development Roadmap

```
Phase 4 (Q2 2025)
├── Security Enhancement
├── Advanced Analytics
├── Team Collaboration
└── Mobile Applications

Phase 5 (Q3 2025)  
├── AI/ML Integration
├── Marketplace Platform
├── Enterprise Features
└── Advanced Automation
```

---

## 📞 Support & Resources

### Getting Help

- **Documentation**: This file and inline code documentation
- **API Documentation**: http://your-server:8000/docs (when running)
- **Community**: GitHub issues and discussions
- **Professional Support**: Available for enterprise deployments

### Useful Links

- **Streamlit Documentation**: https://docs.streamlit.io/
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **PostgreSQL Documentation**: https://www.postgresql.org/docs/
- **Redis Documentation**: https://redis.io/documentation
- **Docker Documentation**: https://docs.docker.com/

---

**PowerPy Phase 3** - Production-ready Business Intelligence Platform  
*Empowering data-driven decisions with enterprise-grade security and scalability*

© 2025 MiniMax Agent - All rights reserved