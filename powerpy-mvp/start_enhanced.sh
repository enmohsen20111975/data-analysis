#!/bin/bash

# PowerPy Enhanced MVP Startup Script
# Phase 2 - Complete enhanced Business Intelligence Platform

set -e

echo "🚀 Starting PowerPy Enhanced MVP - Business Intelligence Platform"
echo "=================================================================="

# Check Python version
python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
echo "🐍 Python Version: $python_version"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install Phase 2 enhanced requirements
if [ -f "requirements-phase2.txt" ]; then
    echo "📦 Installing Phase 2 enhanced dependencies..."
    pip install -r requirements-phase2.txt
fi

# Install Phase 1 base requirements
if [ -f "requirements.txt" ]; then
    echo "📦 Installing base dependencies..."
    pip install -r requirements.txt
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data exports logs

# Check for enhanced modules
echo "🔍 Checking enhanced modules..."

if python3 -c "import pandas, duckdb, plotly, streamlit" 2>/dev/null; then
    echo "✅ Core modules available"
else
    echo "❌ Some core modules missing. Installing..."
    pip install pandas duckdb plotly streamlit
fi

# Check enhanced features
if python3 -c "
try:
    import psycopg2, pymongo, pymysql, redis
    print('✅ Database connectors available')
    exit(0)
except ImportError:
    print('⚠️ Some database connectors missing - using basic mode')
    exit(1)
" 2>/dev/null; then
    ENHANCED_MODE=true
else
    ENHANCED_MODE=false
fi

# Generate configuration
echo "⚙️ Generating configuration..."
cat > powerpy_config.py << EOF
# PowerPy Enhanced Configuration
import os
from datetime import datetime

# Application Settings
APP_NAME = "PowerPy Enhanced MVP"
APP_VERSION = "2.0.0"
APP_DESCRIPTION = "Python-native Business Intelligence Platform"

# Enhanced Features
ENHANCED_MODE = $ENHANCED_MODE

# Server Configuration
SERVER_HOST = os.getenv('SERVER_HOST', '0.0.0.0')
SERVER_PORT = int(os.getenv('SERVER_PORT', 8501))
SERVER_THREADS = int(os.getenv('SERVER_THREADS', 1))

# Data Configuration
MAX_FILE_SIZE_MB = int(os.getenv('MAX_FILE_SIZE_MB', 100))
ALLOWED_EXTENSIONS = ['csv', 'xlsx', 'xls', 'json', 'parquet']
MAX_ROWS_PER_QUERY = int(os.getenv('MAX_ROWS_PER_QUERY', 1000000))

# Visualization Settings
DEFAULT_CHART_WIDTH = int(os.getenv('DEFAULT_CHART_WIDTH', 800))
DEFAULT_CHART_HEIGHT = int(os.getenv('DEFAULT_CHART_HEIGHT', 500))
MAX_CONCURRENT_CHARTS = int(os.getenv('MAX_CONCURRENT_CHARTS', 10))

# Dashboard Settings
MAX_DASHBOARD_ITEMS = int(os.getenv('MAX_DASHBOARD_ITEMS', 12))
DEFAULT_DASHBOARD_COLUMNS = int(os.getenv('DEFAULT_DASHBOARD_COLUMNS', 2))

# Performance Settings
CACHE_TTL_SECONDS = int(os.getenv('CACHE_TTL_SECONDS', 3600))
DUCKDB_MEMORY_LIMIT = os.getenv('DUCKDB_MEMORY_LIMIT', '2GB')
ENABLE_PARALLEL_PROCESSING = os.getenv('ENABLE_PARALLEL_PROCESSING', 'true').lower() == 'true'

# Database Configuration (if enhanced mode)
DATABASE_CONNECTORS = {
    'postgresql': {
        'enabled': $ENHANCED_MODE,
        'port': 5432
    },
    'mysql': {
        'enabled': $ENHANCED_MODE,
        'port': 3306
    },
    'mongodb': {
        'enabled': $ENHANCED_MODE,
        'port': 27017
    },
    'redis': {
        'enabled': $ENHANCED_MODE,
        'port': 6379
    }
}

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'logs/powerpy.log')

# Generated at: $(date)
EOF

echo "✅ Configuration generated"

# Start application
echo ""
echo "🎯 Starting PowerPy Enhanced MVP..."
echo "===================================="

if [ "$ENHANCED_MODE" = true ]; then
    echo "✅ Enhanced Mode: ENABLED"
    echo "🔗 Features: Database connectors, Advanced VQL, Enhanced visualizations"
else
    echo "⚠️ Enhanced Mode: DISABLED (basic functionality only)"
    echo "💡 Install database connectors for enhanced features"
fi

echo ""
echo "📊 Features Available:"
echo "  • Enhanced Data Sources (CSV, Excel, JSON, Parquet)"
if [ "$ENHANCED_MODE" = true ]; then
    echo "  • Database Connectors (PostgreSQL, MySQL, MongoDB, Redis)"
    echo "  • Advanced VQL Engine with complex queries"
    echo "  • Enhanced Visualizations (Sankey, Radar, Waterfall, etc.)"
else
    echo "  • Basic data file uploads"
    echo "  • Simple VQL queries"
    echo "  • Standard visualizations (Bar, Line, Scatter, etc.)"
fi
echo "  • Dashboard Studio with multiple layouts"
echo "  • Performance Analytics"
echo "  • Export & Import functionality"
echo ""

# Launch Streamlit
if [ "$1" = "--dev" ]; then
    echo "🚀 Starting in development mode..."
    streamlit run main_enhanced.py --server.port=$SERVER_PORT --server.address=$SERVER_HOST --server.headless=false
else
    echo "🚀 Starting in production mode..."
    streamlit run main_enhanced.py --server.port=$SERVER_PORT --server.address=$SERVER_HOST --server.headless=true --server.browser.gatherUsageStats=false
fi