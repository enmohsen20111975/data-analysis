#!/bin/bash

# PowerPy Enhanced - Phase 7 Deployment Script
# Advanced Data Operations & Export Capabilities
# Complete Business Intelligence Platform

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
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

# Banner
echo -e "${BLUE}"
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║               PowerPy Enhanced - Phase 7                      ║"
echo "║         Advanced Data Operations & Export Platform           ║"
echo "║                                                               ║"
echo "║  📊 Complete Business Intelligence Solution                  ║"
echo "║  🔧 Cross-Sheet Operations & Advanced Analytics              ║"
echo "║  📤 Professional Export Capabilities (Excel, PDF, HTML)      ║"
echo "║  🚀 Enterprise-Ready Deployment                              ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Configuration
APP_NAME="powerpy-enhanced"
APP_VERSION="7.0"
PYTHON_VERSION="3.9"
INSTALL_DIR="$HOME/powerpy-enhanced"
VENV_NAME="powerpy-env"
PORT=8501

# Create installation directory
log_info "Creating installation directory: $INSTALL_DIR"
mkdir -p "$INSTALL_DIR"
cd "$INSTALL_DIR"

# Check Python version
log_info "Checking Python version..."
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
if [[ $(echo "$python_version >= $PYTHON_VERSION" | bc -l) -eq 0 ]]; then
    log_error "Python $PYTHON_VERSION or higher is required. Found: $python_version"
    exit 1
fi
log_success "Python version check passed: $python_version"

# Create virtual environment
log_info "Creating Python virtual environment..."
python3 -m venv "$VENV_NAME"
source "$VENV_NAME/bin/activate"

# Upgrade pip
log_info "Upgrading pip..."
pip install --upgrade pip

# Install Phase 7 requirements
log_info "Installing PowerPy Enhanced Phase 7 requirements..."
if [ -f "requirements-phase7.txt" ]; then
    pip install -r requirements-phase7.txt
    log_success "Phase 7 requirements installed successfully"
else
    log_warning "requirements-phase7.txt not found, installing core packages..."
    pip install streamlit pandas numpy plotly openpyxl chardet python-magic
fi

# Create data directories
log_info "Creating data directories..."
mkdir -p data/{import,export,cache,temp}
mkdir -p logs
mkdir -p config
mkdir -p templates
mkdir -p exports/{excel,csv,json,pdf,html}

# Create application configuration
log_info "Creating application configuration..."
cat > config/app_config.yaml << 'EOF'
# PowerPy Enhanced - Phase 7 Configuration

app:
  name: "PowerPy Enhanced"
  version: "7.0"
  description: "Advanced Data Operations & Export Platform"

ui:
  theme: "professional"
  sidebar_width: "300px"
  chart_height: "500px"
  page_layout: "wide"

data:
  max_file_size_mb: 100
  allowed_formats: ["xlsx", "xls", "csv", "json", "txt", "tsv"]
  encoding_detection: true
  data_validation: true

export:
  default_formats: ["excel", "pdf", "html"]
  batch_export: true
  report_templates: 6
  chart_types: 15

security:
  max_upload_size: 104857600  # 100MB in bytes
  allowed_extensions: [".xlsx", ".xls", ".csv", ".json", ".txt", ".tsv"]

performance:
  cache_enabled: true
  max_cache_size: "1GB"
  parallel_processing: true

logging:
  level: "INFO"
  file: "logs/powerpy.log"
  max_size: "10MB"
  backup_count: 5
EOF

# Create production configuration
log_info "Creating production environment configuration..."
cat > config/production.yaml << 'EOF'
# Production Configuration for PowerPy Enhanced

server:
  port: 8501
  host: "0.0.0.0"
  enable_cors: true
  enable_xsrf_protection: true

security:
  enable_authentication: false  # Enable for production use
  session_timeout: 3600  # 1 hour
  file_upload_validation: true

performance:
  enable_caching: true
  cache_expiration: 3600
  max_concurrent_users: 100

monitoring:
  enable_metrics: true
  health_check_endpoint: "/health"
  performance_monitoring: true
EOF

# Create startup script
log_info "Creating startup script..."
cat > start_powerpy.sh << 'EOF'
#!/bin/bash

# PowerPy Enhanced - Phase 7 Startup Script

set -e

# Load environment
source ./powerpy-env/bin/activate
export STREAMLIT_SERVER_PORT=8501
export STREAMLIT_SERVER_HOST=0.0.0.0
export STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Set environment variables
export PYTHONPATH="$PWD:$PYTHONPATH"
export POWERPY_CONFIG_PATH="$PWD/config"
export POWERPY_DATA_PATH="$PWD/data"

# Create log directory if it doesn't exist
mkdir -p logs

# Start the application
echo "🚀 Starting PowerPy Enhanced - Phase 7..."
echo "📍 Access URL: http://localhost:8501"
echo "📊 Features: Advanced Data Operations & Export Capabilities"
echo ""
echo "⚡ Available Modules:"
echo "   📤 Data Import (Multi-format)"
echo "   🔍 Visual Query Builder"
echo "   📊 Advanced Chart Builder (15+ types)"
echo "   🔧 Data Operations (Compare, Merge, Calculate)"
echo "   📈 Templates (6 industry-specific)"
echo "   📤 Export (Excel, PDF, HTML, JSON)"
echo ""

# Check for config files
if [ ! -f "config/app_config.yaml" ]; then
    echo "⚠️  Warning: Configuration file not found. Using defaults."
fi

# Start Streamlit
streamlit run powerpy_enhanced_main_phase7.py \
    --server.port $STREAMLIT_SERVER_PORT \
    --server.address $STREAMLIT_SERVER_HOST \
    --server.headless true \
    --server.fileWatcherType none \
    --theme.base "light" \
    --theme.primaryColor "#1f77b4" \
    --theme.backgroundColor "#ffffff" \
    --theme.secondaryBackgroundColor "#f0f2f6" \
    --theme.textColor "#262730"
EOF

chmod +x start_powerpy.sh

# Create development startup script
log_info "Creating development startup script..."
cat > dev_start.sh << 'EOF'
#!/bin/bash

# PowerPy Enhanced - Development Startup

source ./powerpy-env/bin/activate
export PYTHONPATH="$PWD:$PYTHONPATH"

echo "🛠️  Starting PowerPy Enhanced in Development Mode..."
echo "📍 Auto-reload enabled for rapid development"
echo "🔧 Debug information will be displayed"
echo ""

streamlit run powerpy_enhanced_main_phase7.py \
    --server.runOnSave true \
    --server.fileWatcherType "auto" \
    --logger.level "debug" \
    --theme.base "light" \
    --theme.primaryColor "#1f77b4"
EOF

chmod +x dev_start.sh

# Create system service file
log_info "Creating system service configuration..."
cat > powerpy-enhanced.service << 'EOF'
[Unit]
Description=PowerPy Enhanced - Business Intelligence Platform (Phase 7)
After=network.target

[Service]
Type=simple
User=powerpy
Group=powerpy
WorkingDirectory=/home/powerpy/powerpy-enhanced
Environment=PATH=/home/powerpy/powerpy-enhanced/powerpy-env/bin
ExecStart=/home/powerpy/powerpy-enhanced/powerpy-env/bin/streamlit run powerpy_enhanced_main_phase7.py --server.port 8501 --server.address 0.0.0.0
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Create nginx configuration (optional)
log_info "Creating nginx reverse proxy configuration..."
cat > nginx-powerpy.conf << 'EOF'
server {
    listen 80;
    server_name your-domain.com;  # Replace with your domain
    
    location / {
        proxy_pass http://127.0.0.1:8501;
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
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
}
EOF

# Create backup script
log_info "Creating data backup script..."
cat > backup_data.sh << 'EOF'
#!/bin/bash

# PowerPy Enhanced Data Backup Script

BACKUP_DIR="$HOME/powerpy-backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_NAME="powerpy_backup_$TIMESTAMP"

mkdir -p "$BACKUP_DIR"

# Backup data and configuration
tar -czf "$BACKUP_DIR/$BACKUP_NAME.tar.gz" \
    data/ \
    config/ \
    logs/ \
    *.py \
    requirements*.txt \
    *.sh

echo "✅ Backup created: $BACKUP_DIR/$BACKUP_NAME.tar.gz"

# Keep only last 10 backups
cd "$BACKUP_DIR"
ls -t powerpy_backup_*.tar.gz | tail -n +11 | xargs -r rm --

echo "🧹 Old backups cleaned up"
EOF

chmod +x backup_data.sh

# Create health check script
log_info "Creating health check script..."
cat > health_check.sh << 'EOF'
#!/bin/bash

# PowerPy Enhanced Health Check

APP_PORT=8501
LOG_FILE="logs/health_check.log"

check_service() {
    if curl -s http://localhost:$APP_PORT > /dev/null; then
        echo "✅ PowerPy Enhanced is running on port $APP_PORT"
        return 0
    else
        echo "❌ PowerPy Enhanced is not responding on port $APP_PORT"
        return 1
    fi
}

check_disk_space() {
    DISK_USAGE=$(df . | tail -1 | awk '{print $5}' | sed 's/%//')
    if [ $DISK_USAGE -gt 90 ]; then
        echo "⚠️  Warning: Disk usage is ${DISK_USAGE}%"
        return 1
    else
        echo "✅ Disk usage is OK: ${DISK_USAGE}%"
        return 0
    fi
}

check_log_size() {
    if [ -f "logs/powerpy.log" ]; then
        LOG_SIZE=$(stat -c%s "logs/powerpy.log" 2>/dev/null || echo 0)
        if [ $LOG_SIZE -gt 10485760 ]; then  # 10MB
            echo "⚠️  Warning: Log file size is $(($LOG_SIZE / 1048576))MB"
            echo "📝 Consider rotating logs"
            return 1
        else
            echo "✅ Log file size is OK: $(($LOG_SIZE / 1024))KB"
            return 0
        fi
    else
        echo "ℹ️  Log file not found"
        return 0
    fi
}

echo "🏥 PowerPy Enhanced Health Check - $(date)"
echo "========================================"

check_service
check_disk_space  
check_log_size

echo "========================================"
echo "🏁 Health check completed"

# Log to file
echo "$(date): Health check completed" >> "$LOG_FILE"
EOF

chmod +x health_check.sh

# Create update script
log_info "Creating update script..."
cat > update_powerpy.sh << 'EOF'
#!/bin/bash

# PowerPy Enhanced Update Script

set -e

log_info() {
    echo -e "\033[0;34m[INFO]\033[0m $1"
}

log_success() {
    echo -e "\033[0;32m[SUCCESS]\033[0m $1"
}

log_error() {
    echo -e "\033[0;31m[ERROR]\033[0m $1"
}

log_info "🔄 Starting PowerPy Enhanced Update..."

# Backup current installation
log_info "Creating backup before update..."
./backup_data.sh

# Stop current service
log_info "Stopping PowerPy service..."
pkill -f "streamlit.*powerpy" || true

# Update code (assuming you're using git)
if [ -d ".git" ]; then
    log_info "Updating source code..."
    git pull origin main || log_warning "Git update failed, continuing..."
fi

# Update requirements
log_info "Updating dependencies..."
source powerpy-env/bin/activate
pip install --upgrade -r requirements-phase7.txt

# Restart service
log_info "Restarting PowerPy Enhanced..."
./start_powerpy.sh &

# Wait for service to start
sleep 10

# Health check
if curl -s http://localhost:8501 > /dev/null; then
    log_success "✅ PowerPy Enhanced updated and running successfully!"
else
    log_error "❌ Update completed but service may not be running correctly"
fi

log_info "🔄 Update completed"
EOF

chmod +x update_powerpy.sh

# Create comprehensive README
log_info "Creating comprehensive documentation..."
cat > README_Phase7.md << 'EOF'
# PowerPy Enhanced - Phase 7
## Advanced Data Operations & Export Platform

### 🚀 Overview
PowerPy Enhanced Phase 7 is a complete business intelligence platform featuring advanced data operations, cross-sheet calculations, and professional export capabilities.

### ✨ Key Features
- **📤 Universal Data Import**: Excel, CSV, JSON, Text with auto-detection
- **🔍 Visual Query Builder**: Drag-and-drop interface (no SQL required)
- **📊 Advanced Charts**: 15+ professional chart types with customization
- **🔧 Data Operations**: Cross-sheet calculations, comparison, merging
- **📈 Templates**: 6 industry-specific ready-to-use templates
- **📤 Export Options**: Excel, CSV, PDF, HTML, JSON with batch export

### 🛠️ Installation

#### Prerequisites
- Python 3.9 or higher
- 2GB RAM minimum (4GB recommended)
- 1GB disk space

#### Quick Start
```bash
# Make deployment script executable
chmod +x start_powerpy.sh

# Run the application
./start_powerpy.sh
```

#### Development Mode
```bash
# Start in development mode with auto-reload
./dev_start.sh
```

### 📁 Project Structure
```
powerpy-enhanced/
├── powerpy_enhanced_main_phase7.py    # Main application
├── universal_data_importer.py          # Data import engine
├── visual_query_builder.py            # Query builder
├── advanced_chart_customizer.py       # Chart creation
├── advanced_data_operations.py        # Data operations
├── export_module.py                   # Export functionality
├── requirements-phase7.txt            # Dependencies
├── config/
│   ├── app_config.yaml               # Application configuration
│   └── production.yaml               # Production settings
├── data/
│   ├── import/                       # Imported data
│   ├── export/                       # Generated exports
│   └── cache/                        # Cache files
├── logs/                             # Application logs
├── start_powerpy.sh                  # Production startup
├── dev_start.sh                      # Development startup
├── backup_data.sh                    # Data backup
└── health_check.sh                   # Health monitoring
```

### 🎯 Usage Guide

#### 1. Data Import
- Navigate to "📤 Data Import"
- Upload Excel, CSV, JSON, or text files
- Automatic data type detection and validation
- Multi-sheet support

#### 2. Query Building
- Use "🔍 Visual Query Builder"
- Drag and drop fields for filtering
- No SQL knowledge required
- Real-time query preview

#### 3. Chart Creation
- Select from 15+ chart types
- Customize colors, styles, and layouts
- KPI equation editor for calculations
- Interactive visualizations

#### 4. Data Operations
- Compare two sheets for differences
- Merge sheets with various join types
- Cross-sheet calculations and formulas
- Data validation and anomaly detection

#### 5. Templates
- 6 industry-specific templates
- Executive, Sales, Financial, Marketing, Operations, Customer
- One-click dashboard generation

#### 6. Export Options
- **Excel**: Multiple sheets with formatting
- **PDF**: Professional reports and charts
- **HTML**: Interactive web dashboards
- **CSV**: Single sheet exports
- **JSON**: Structured data format
- **Batch**: All formats simultaneously

### 🔧 Configuration

#### Application Settings
Edit `config/app_config.yaml` for:
- File size limits
- Supported formats
- UI theme preferences
- Performance settings

#### Production Settings
Edit `config/production.yaml` for:
- Server configuration
- Security settings
- Performance tuning

### 🏗️ Architecture

#### Core Components
- **Streamlit**: Web framework for interactive UI
- **Pandas**: Data processing and analysis
- **Plotly**: Interactive visualizations
- **Openpyxl**: Excel file handling
- **Kaleido**: PDF generation

#### Data Flow
```
User Input → Universal Importer → Data Validation → Query Builder → Chart Creation → Export
```

### 📊 Supported File Formats

#### Import Formats
- **Excel**: .xlsx, .xls (multiple sheets supported)
- **CSV**: Auto-encoding detection
- **JSON**: Flat and nested structures
- **Text**: .txt, .tsv with delimiter detection

#### Export Formats
- **Excel**: Multi-sheet with formatting
- **PDF**: Static reports and charts
- **HTML**: Interactive web dashboards
- **CSV**: Single sheet data export
- **JSON**: Structured data format

### 🔐 Security Features
- File type validation
- Size limit enforcement
- Input sanitization
- No external dependencies for core features
- Configurable authentication (production)

### 📈 Performance Optimizations
- Efficient memory usage
- Parallel processing where possible
- Intelligent caching
- Progressive loading for large datasets
- Background processing for exports

### 🛠️ Maintenance

#### Health Monitoring
```bash
# Check application status
./health_check.sh

# Automated health check (add to cron)
*/15 * * * * /path/to/powerpy-enhanced/health_check.sh
```

#### Backup Strategy
```bash
# Manual backup
./backup_data.sh

# Automated daily backup (add to cron)
0 2 * * * /path/to/powerpy-enhanced/backup_data.sh
```

#### Updates
```bash
# Update to latest version
./update_powerpy.sh
```

### 🏢 Deployment Options

#### Local Development
```bash
./start_powerpy.sh
```

#### Production Server
```bash
# Using systemd service
sudo cp powerpy-enhanced.service /etc/systemd/system/
sudo systemctl enable powerpy-enhanced
sudo systemctl start powerpy-enhanced
```

#### Docker (Future)
Containerized deployment coming in next version.

### 📞 Support & Troubleshooting

#### Common Issues
1. **Import Errors**: Check file format and size limits
2. **Chart Display**: Ensure Plotly dependencies are installed
3. **Export Issues**: Verify file permissions and disk space
4. **Performance**: Monitor memory usage and data size

#### Logs
- Application logs: `logs/powerpy.log`
- Health check logs: `logs/health_check.log`

#### Getting Help
- Check the health check script output
- Review application logs for errors
- Verify configuration files
- Ensure all dependencies are installed

### 🏆 Phase 7 Highlights
- **Cross-Sheet Operations**: Compare, merge, calculate across multiple sheets
- **Professional Export**: PDF reports, interactive HTML dashboards
- **Advanced Analytics**: Data validation, anomaly detection, statistics
- **Industry Templates**: Ready-to-use dashboards for 6 business areas
- **Enhanced UX**: Improved navigation, responsive design, better workflows

### 🔮 Roadmap
- Real-time data connections (APIs, databases)
- Collaborative features (team sharing, comments)
- Mobile-responsive interface
- Advanced ML integrations
- Multi-language support

### 📄 License
Built by MiniMax Agent for professional data analysis.

---
*PowerPy Enhanced Phase 7 - From Data to Insights to Action*
EOF

# Final setup verification
log_info "Performing final setup verification..."

# Test Python imports
python3 -c "
import sys
sys.path.append('.')

# Test critical imports
try:
    import streamlit
    import pandas as pd
    import plotly
    import numpy as np
    print('✅ Core dependencies imported successfully')
except ImportError as e:
    print(f'❌ Import error: {e}')
    exit(1)
"

# Test application files
required_files=(
    "powerpy_enhanced_main_phase7.py"
    "universal_data_importer.py"
    "visual_query_builder.py"
    "advanced_chart_customizer.py"
    "advanced_data_operations.py"
    "export_module.py"
    "requirements-phase7.txt"
    "config/app_config.yaml"
)

for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        log_success "✓ $file found"
    else
        log_error "✗ $file missing"
        exit 1
    fi
done

# Test script permissions
scripts=("start_powerpy.sh" "dev_start.sh" "backup_data.sh" "health_check.sh" "update_powerpy.sh")
for script in "${scripts[@]}"; do
    if [ -x "$script" ]; then
        log_success "✓ $script is executable"
    else
        log_warning "⚠ $script may need chmod +x"
    fi
done

# Final summary
echo ""
log_success "🎉 PowerPy Enhanced Phase 7 deployment completed successfully!"
echo ""
echo -e "${BLUE}📍 Installation Details:${NC}"
echo "   📁 Installation Directory: $INSTALL_DIR"
echo "   🐍 Python Version: $python_version" 
echo "   📦 Dependencies: Installed"
echo "   ⚙️  Configuration: Created"
echo "   📜 Scripts: Ready"
echo ""
echo -e "${BLUE}🚀 Quick Start:${NC}"
echo "   1. cd $INSTALL_DIR"
echo "   2. ./start_powerpy.sh"
echo "   3. Open browser: http://localhost:8501"
echo ""
echo -e "${BLUE}📚 Documentation:${NC}"
echo "   📖 README: README_Phase7.md"
echo "   🔧 Config: config/app_config.yaml"
echo "   📊 Health: ./health_check.sh"
echo "   💾 Backup: ./backup_data.sh"
echo ""
echo -e "${BLUE}🎯 Phase 7 Features Ready:${NC}"
echo "   ✅ Universal Data Import (4 formats)"
echo "   ✅ Visual Query Builder (drag & drop)"
echo "   ✅ Advanced Chart Builder (15+ types)"
echo "   ✅ Cross-Sheet Operations (compare, merge, calculate)"
echo "   ✅ Professional Export (Excel, PDF, HTML, JSON)"
echo "   ✅ Industry Templates (6 ready-to-use)"
echo "   ✅ Data Validation & Analytics"
echo ""
echo -e "${GREEN}🔔 Ready for Business Intelligence!${NC}"
echo ""
echo "Press Ctrl+C to exit this script."
echo "PowerPy Enhanced Phase 7 is ready to launch!"