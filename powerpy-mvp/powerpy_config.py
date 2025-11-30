# PowerPy Enhanced Configuration
import os
from datetime import datetime

# Application Settings
APP_NAME = "PowerPy Enhanced MVP"
APP_VERSION = "2.0.0"
APP_DESCRIPTION = "Python-native Business Intelligence Platform"

# Enhanced Features
# We default to True as we are installing all dependencies
ENHANCED_MODE = True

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
        'enabled': ENHANCED_MODE,
        'port': 5432
    },
    'mysql': {
        'enabled': ENHANCED_MODE,
        'port': 3306
    },
    'mongodb': {
        'enabled': ENHANCED_MODE,
        'port': 27017
    },
    'redis': {
        'enabled': ENHANCED_MODE,
        'port': 6379
    }
}

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'logs/powerpy.log')
