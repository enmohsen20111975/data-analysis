# 🚀 PowerPy MVP - Business Intelligence Platform

A **Python-native Business Intelligence platform** with VQL (Visual Query Language) engine and interactive visualizations. Built for VPS deployment with production-ready features.

## 🌟 Features

### 📊 Core Capabilities
- **VQL Engine**: Visual Query Language for intuitive data analysis
- **Data Upload**: Support for CSV, Excel, JSON files
- **Interactive Visualizations**: Bar, Line, Scatter, Pie, Heatmap, Table
- **Dashboard Builder**: Create and share interactive dashboards
- **Real-time Processing**: DuckDB-powered fast data analysis
- **Export Options**: Download results and configurations

### 🏗️ Architecture
- **Backend**: FastAPI + DuckDB + Pandas/Polars
- **Frontend**: Streamlit (Python web framework)
- **Visualization**: Plotly + Bokeh
- **Data Processing**: In-memory DuckDB with SQL queries
- **Deployment**: Docker + Docker Compose

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose installed
- VPS with at least 2GB RAM
- Linux/Ubuntu server recommended

### Installation & Deployment

1. **Clone/Copy the project files** to your VPS:
   ```bash
   # Create project directory
   mkdir /opt/powerpy
   cd /opt/powerpy
   
   # Copy all files from powerpy-mvp folder
   # (Copy the entire folder contents to /opt/powerpy/)
   ```

2. **Make startup script executable**:
   ```bash
   chmod +x start.sh
   ```

3. **Start PowerPy**:
   ```bash
   ./start.sh
   ```

4. **Access your application**:
   - Open browser: `http://your-server-ip:8501`
   - Default port: 8501

## 📋 Usage Guide

### 1. Data Upload
- Upload CSV, Excel, or JSON files
- Automatic data type detection
- Preview sample data
- Multiple file support

### 2. Query Builder
- Build VQL queries visually
- Add filters and conditions
- Configure visualization settings
- Execute and preview results

### 3. Visualizations
- **Bar Charts**: Compare categories
- **Line Charts**: Time series analysis
- **Scatter Plots**: Correlation analysis
- **Pie Charts**: Proportional data
- **Heatmaps**: Correlation matrices
- **Tables**: Raw data display

### 4. Dashboard Builder
- Combine multiple visualizations
- Different layout options (grid, vertical, horizontal)
- Save and share dashboards
- Export configurations

## 🔧 Configuration

### Environment Variables
Modify `config.ini` or set environment variables:

```bash
# Server settings
export SERVER_PORT=8501
export SERVER_HOST=0.0.0.0

# Data limits
export MAX_FILE_SIZE_MB=100
export MAX_ROWS_PER_QUERY=1000000
```

### Docker Configuration
Edit `docker-compose.yml` to customize:

```yaml
services:
  powerpy:
    ports:
      - "8501:8501"  # Change port here
    environment:
      - STREAMLIT_SERVER_PORT=8501
    volumes:
      - ./data:/app/data     # Persistent data
      - ./exports:/app/exports # Export files
```

## 📊 Performance

### Recommended VPS Specifications
- **Minimum**: 2GB RAM, 1 CPU, 20GB SSD
- **Recommended**: 4GB RAM, 2 CPU, 50GB SSD
- **High Volume**: 8GB RAM, 4 CPU, 100GB SSD

### Capacity Planning
- **Concurrent Users**: 5-50 (depending on server specs)
- **File Size Limit**: 100MB per file (configurable)
- **Data Processing**: Up to 1M rows efficiently
- **Response Time**: <2 seconds for typical queries

## 🛠️ Management

### Start/Stop Services
```bash
# Start PowerPy
docker-compose up -d

# Stop PowerPy
docker-compose down

# View logs
docker-compose logs -f

# Restart
docker-compose restart
```

### Data Management
- **Data Storage**: `/opt/powerpy/data/` (persistent)
- **Export Files**: `/opt/powerpy/exports/`
- **Logs**: `docker-compose logs`

### Updates
```bash
# Pull latest changes
git pull origin main  # if using git

# Rebuild and restart
docker-compose build --no-cache
docker-compose up -d
```

## 🔒 Security

### Production Deployment
1. **Reverse Proxy**: Use Nginx/Apache for SSL
2. **Firewall**: Restrict access to port 8501
3. **Authentication**: Enable basic auth if needed
4. **Updates**: Keep Docker images updated

### SSL/HTTPS Setup (Optional)
```nginx
# Example Nginx configuration
server {
    listen 443 ssl;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## 📈 Scaling

### Horizontal Scaling
- **Load Balancer**: Use Nginx or HAProxy
- **Multiple Instances**: Deploy on different ports
- **Shared Storage**: Use NFS for data directory

### Vertical Scaling
- **RAM**: Increase for larger datasets
- **CPU**: More cores for concurrent processing
- **Storage**: SSD for better I/O performance

## 🔍 Troubleshooting

### Common Issues

**Port already in use:**
```bash
# Check what's using port 8501
sudo lsof -i :8501

# Kill process if needed
sudo kill -9 <PID>
```

**Docker issues:**
```bash
# Clean up Docker
docker system prune -a

# Rebuild from scratch
docker-compose down --volumes --remove-orphans
docker-compose build --no-cache
docker-compose up -d
```

**Memory issues:**
- Increase VPS RAM
- Reduce `MAX_FILE_SIZE_MB` in config
- Enable swap if needed

**Database errors:**
- Check DuckDB logs: `docker-compose logs powerpy`
- Verify file permissions: `ls -la data/`

### Log Analysis
```bash
# View all logs
docker-compose logs

# Real-time logs
docker-compose logs -f

# Specific service
docker-compose logs powerpy
```

## 🚧 Development

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run Streamlit directly
streamlit run main.py
```

### Adding Features
1. Edit `main.py` for core functionality
2. Modify `requirements.txt` for new dependencies
3. Test locally first
4. Rebuild Docker image: `docker-compose build`

## 📞 Support

### Getting Help
1. Check logs: `docker-compose logs`
2. Verify configuration files
3. Test with sample data
4. Check system resources

### Feature Requests
- Document your specific use case
- Provide sample data structure
- Describe expected workflow

## 📄 License

This is a MVP version. Commercial use terms to be defined.

---

**🎯 Ready to deploy?** Run `./start.sh` and start analyzing your data!

**📊 Questions?** Check the troubleshooting section or review the logs for detailed error messages.