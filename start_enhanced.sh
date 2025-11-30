#!/bin/bash
# PowerPy Enhanced - Phase 6 Deployment Script
# Professional Business Intelligence Platform
# Author: MiniMax Agent

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
APP_NAME="PowerPy Enhanced"
VERSION="6.0.0"
PORT=8501
HOST="0.0.0.0"
LOG_FILE="powerpy_enhanced.log"

# Functions
print_header() {
    echo -e "${BLUE}"
    echo "=================================================="
    echo "  📊 $APP_NAME v$VERSION"
    echo "  Professional Business Intelligence Platform"
    echo "=================================================="
    echo -e "${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

check_requirements() {
    echo -e "${BLUE}🔍 Checking System Requirements...${NC}"
    
    # Check Python version
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
        print_success "Python $PYTHON_VERSION found"
        
        # Check if Python version is >= 3.8
        if python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
            print_success "Python version meets requirements (>= 3.8)"
        else
            print_error "Python 3.8+ required. Current version: $PYTHON_VERSION"
            exit 1
        fi
    else
        print_error "Python 3 not found. Please install Python 3.8 or higher."
        exit 1
    fi
    
    # Check pip
    if command -v pip3 &> /dev/null; then
        print_success "pip3 found"
    else
        print_error "pip3 not found. Please install pip3."
        exit 1
    fi
    
    # Check available memory
    if command -v free &> /dev/null; then
        MEMORY_GB=$(free -g | awk '/^Mem:/{print $2}')
        if [ "$MEMORY_GB" -ge 4 ]; then
            print_success "Sufficient memory available: ${MEMORY_GB}GB"
        else
            print_warning "Low memory detected: ${MEMORY_GB}GB. 8GB+ recommended for large datasets."
        fi
    fi
    
    # Check disk space
    AVAILABLE_SPACE=$(df -BG . | awk 'NR==2 {print $4}' | sed 's/G//')
    if [ "$AVAILABLE_SPACE" -ge 5 ]; then
        print_success "Sufficient disk space: ${AVAILABLE_SPACE}GB"
    else
        print_warning "Limited disk space: ${AVAILABLE_SPACE}GB. 5GB+ recommended."
    fi
}

setup_environment() {
    echo -e "${BLUE}🔧 Setting Up Environment...${NC}"
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        print_success "Creating virtual environment..."
        python3 -m venv venv
    else
        print_success "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    print_success "Activating virtual environment..."
    source venv/bin/activate
    
    # Upgrade pip
    print_success "Upgrading pip..."
    pip install --upgrade pip
    
    # Install dependencies
    if [ -f "requirements-phase6.txt" ]; then
        print_success "Installing dependencies from requirements-phase6.txt..."
        pip install -r requirements-phase6.txt
    else
        print_warning "requirements-phase6.txt not found. Installing minimal dependencies..."
        pip install streamlit pandas numpy plotly openpyxl chardet
    fi
    
    # Install optional dependencies for enhanced features
    print_success "Installing optional dependencies for enhanced features..."
    pip install streamlit-option-menu streamlit-aggrid seaborn matplotlib scipy scikit-learn
    
    print_success "Environment setup complete!"
}

check_dependencies() {
    echo -e "${BLUE}📦 Checking Dependencies...${NC}"
    
    # Check if main application file exists
    if [ ! -f "powerpy_enhanced_main.py" ]; then
        print_error "powerpy_enhanced_main.py not found!"
        echo "Please ensure all Phase 6 files are present:"
        echo "- powerpy_enhanced_main.py"
        echo "- universal_data_importer.py"
        echo "- visual_query_builder.py"
        echo "- advanced_chart_customizer.py"
        echo "- requirements-phase6.txt"
        exit 1
    fi
    
    # Check if all required modules exist
    REQUIRED_FILES=(
        "universal_data_importer.py"
        "visual_query_builder.py"
        "advanced_chart_customizer.py"
    )
    
    for file in "${REQUIRED_FILES[@]}"; do
        if [ -f "$file" ]; then
            print_success "$file found"
        else
            print_warning "$file missing - some features may not work"
        fi
    done
}

create_directories() {
    echo -e "${BLUE}📁 Creating Directory Structure...${NC}"
    
    # Create necessary directories
    DIRECTORIES=("data" "exports" "logs" "temp" "uploads")
    
    for dir in "${DIRECTORIES[@]}"; do
        if [ ! -d "$dir" ]; then
            mkdir -p "$dir"
            print_success "Created directory: $dir"
        else
            print_success "Directory already exists: $dir"
        fi
    done
    
    # Set permissions
    chmod 755 data exports logs temp uploads
    print_success "Directory permissions set"
}

create_config() {
    echo -e "${BLUE}⚙️  Creating Configuration...${NC}"
    
    # Create Streamlit config
    mkdir -p ~/.streamlit
    
    cat > ~/.streamlit/config.toml << EOF
[server]
port = $PORT
address = "$HOST"
headless = true
enableCORS = false
enableXsrfProtection = false
maxUploadSize = 100
maxMessageSize = 200

[browser]
gatherUsageStats = false
showErrorDetails = false

[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"

[client]
showErrorDetails = false
toolbarMode = "auto"

[mapbox]
token = ""

[deprecation]
showimageFormat = false
showfileUploaderEncoding = false
showfileUploaderProgress = false
EOF
    
    print_success "Streamlit configuration created"
    
    # Create environment file
    cat > .env << EOF
# PowerPy Enhanced Configuration
POWERPY_VERSION=$VERSION
POWERPY_PORT=$PORT
POWERPY_HOST=$HOST
POWERPY_LOG_LEVEL=INFO
POWERPY_MAX_FILE_SIZE=100
POWERPY_DEFAULT_CHUNK_SIZE=10000
POWERPY_ENABLE_CACHE=true
POWERPY_DEBUG=false
EOF
    
    print_success "Environment configuration created"
}

validate_installation() {
    echo -e "${BLUE}🧪 Validating Installation...${NC}"
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Test Python imports
    print_success "Testing Python dependencies..."
    python3 -c "
import sys
try:
    import streamlit
    print('✅ Streamlit imported successfully')
    import pandas
    print('✅ Pandas imported successfully')
    import numpy
    print('✅ NumPy imported successfully')
    import plotly
    print('✅ Plotly imported successfully')
    import openpyxl
    print('✅ OpenPyXL imported successfully')
    import chardet
    print('✅ Chardet imported successfully')
    print('✅ All core dependencies available')
except ImportError as e:
    print(f'❌ Import error: {e}')
    sys.exit(1)
"
    
    # Test application modules
    print_success "Testing application modules..."
    python3 -c "
import sys
sys.path.append('.')

try:
    from universal_data_importer import DataImportManager
    print('✅ Universal Data Importer imported')
    
    from visual_query_builder import VisualQueryBuilder
    print('✅ Visual Query Builder imported')
    
    from advanced_chart_customizer import AdvancedChartCustomizer
    print('✅ Advanced Chart Customizer imported')
    
    from powerpy_enhanced_main import PowerPyEnhanced
    print('✅ Main application imported')
    
    print('✅ All application modules available')
except ImportError as e:
    print(f'❌ Module import error: {e}')
    sys.exit(1)
"
    
    print_success "Installation validation complete!"
}

start_application() {
    echo -e "${BLUE}🚀 Starting PowerPy Enhanced...${NC}"
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Check if port is already in use
    if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null ; then
        print_warning "Port $PORT is already in use. Please choose a different port."
        read -p "Enter new port (default: 8502): " NEW_PORT
        NEW_PORT=${NEW_PORT:-8502}
        PORT=$NEW_PORT
        
        # Update config with new port
        sed -i "s/port = $PORT/port = $NEW_PORT/g" ~/.streamlit/config.toml
        print_success "Updated port to $NEW_PORT"
    fi
    
    # Create startup script
    cat > start_powerpy.sh << EOF
#!/bin/bash
cd $(pwd)
source venv/bin/activate
exec streamlit run powerpy_enhanced_main.py --server.port=$PORT --server.address=$HOST
EOF
    
    chmod +x start_powerpy.sh
    
    # Start application in background
    print_success "Starting $APP_NAME on http://localhost:$PORT"
    print_success "Application will be available in your browser"
    print_success "Press Ctrl+C to stop the server"
    
    # Log startup
    echo "$(date): Starting PowerPy Enhanced v$VERSION" >> $LOG_FILE
    
    # Start Streamlit
    streamlit run powerpy_enhanced_main.py \
        --server.port=$PORT \
        --server.address=$HOST \
        --server.headless=true \
        --browser.gatherUsageStats=false \
        --server.maxUploadSize=100 \
        --logger.level=info
}

show_usage() {
    echo -e "${BLUE}📖 Usage Information${NC}"
    echo ""
    echo "Available commands:"
    echo "  ./start_enhanced.sh start    - Start the application"
    echo "  ./start_enhanced.sh check    - Check system requirements"
    echo "  ./start_enhanced.sh setup    - Setup environment only"
    echo "  ./start_enhanced.sh validate - Validate installation"
    echo "  ./start_enhanced.sh help     - Show this help"
    echo ""
    echo "After starting:"
    echo "  - Open http://localhost:$PORT in your browser"
    echo "  - Import your data files (Excel, CSV, JSON, Text)"
    echo "  - Use the visual query builder to analyze data"
    echo "  - Create professional charts and dashboards"
    echo ""
    echo "Configuration files:"
    echo "  ~/.streamlit/config.toml - Streamlit configuration"
    echo "  .env - Environment variables"
    echo ""
    echo "Directories:"
    echo "  data/     - Imported datasets"
    echo "  exports/  - Exported files"
    echo "  uploads/  - Temporary upload files"
    echo "  logs/     - Application logs"
}

# Main execution
main() {
    case "${1:-start}" in
        "start")
            print_header
            check_requirements
            check_dependencies
            setup_environment
            create_directories
            create_config
            validate_installation
            start_application
            ;;
        "check")
            print_header
            check_requirements
            ;;
        "setup")
            print_header
            setup_environment
            create_directories
            create_config
            ;;
        "validate")
            print_header
            validate_installation
            ;;
        "help")
            show_usage
            ;;
        *)
            echo "Invalid command: $1"
            echo "Use './start_enhanced.sh help' for usage information"
            exit 1
            ;;
    esac
}

# Run main function with all arguments
main "$@"