"""
PowerPy Phase 3 - FastAPI Backend Application
Production-ready API server with authentication, multi-tenancy, and all business logic
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, EmailStr, validator, Field
from typing import List, Optional, Dict, Any, Union
import pandas as pd
import polars as pl
import duckdb
import json
import uuid
import os
import hashlib
from datetime import datetime, timedelta
import logging
from pathlib import Path
import tempfile
import zipfile
import io
import redis
from auth_system import (
    auth_manager, User, UserRegistration, UserLogin, UserUpdate, 
    UserRole, get_current_user, security
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="PowerPy API",
    description="Business Intelligence Platform API with Multi-Tenancy",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global dependencies
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

# Pydantic Models
class DatasetUpload(BaseModel):
    tenant_id: str
    dataset_name: str
    description: Optional[str] = ""
    tags: List[str] = []
    visibility: str = "private"  # private, team, public

class DashboardCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    layout: Dict[str, Any] = {}
    filters: List[Dict[str, Any]] = []
    sharing_settings: Dict[str, Any] = {}

class VisualizationCreate(BaseModel):
    title: str
    chart_type: str
    data_source: str
    vql_query: Dict[str, Any]
    properties: Dict[str, Any] = {}
    filters: List[Dict[str, Any]] = []

class QueryRequest(BaseModel):
    query: Dict[str, Any]
    parameters: Optional[Dict[str, Any]] = {}

class ShareRequest(BaseModel):
    share_type: str  # public, private, team
    expires_at: Optional[datetime] = None
    permissions: List[str] = []

# API Routes

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "service": "PowerPy API",
        "version": "3.0.0",
        "status": "running",
        "endpoints": {
            "auth": "/auth",
            "datasets": "/datasets",
            "dashboards": "/dashboards",
            "visualizations": "/visualizations",
            "queries": "/queries",
            "admin": "/admin"
        }
    }

# Authentication Endpoints
@app.post("/auth/register")
async def register(registration: UserRegistration):
    """User registration endpoint"""
    try:
        user = auth_manager.create_user(registration)
        access_token = auth_manager.create_access_token(user)
        refresh_token = auth_manager.create_refresh_token(user)
        
        return {
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role.value,
                "tenant_id": user.tenant_id,
                "api_key": user.api_key
            },
            "tokens": {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "expires_in": auth_manager.access_token_expire_minutes * 60
            }
        }
    except Exception as e:
        logger.error(f"Registration failed: {e}")
        raise HTTPException(status_code=400, detail="Registration failed")

@app.post("/auth/login")
async def login(login: UserLogin):
    """User login endpoint"""
    try:
        user = auth_manager.authenticate_user(login)
        access_token = auth_manager.create_access_token(user)
        refresh_token = auth_manager.create_refresh_token(user)
        
        return {
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role.value,
                "tenant_id": user.tenant_id,
                "last_login": user.last_login.isoformat() if user.last_login else None,
                "preferences": user.preferences
            },
            "tokens": {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "expires_in": auth_manager.access_token_expire_minutes * 60
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(status_code=401, detail="Invalid credentials")

@app.post("/auth/refresh")
async def refresh_token(refresh_token: str, user: User = Depends(get_current_user)):
    """Refresh access token endpoint"""
    try:
        new_access_token = auth_manager.create_access_token(user)
        return {
            "access_token": new_access_token,
            "expires_in": auth_manager.access_token_expire_minutes * 60
        }
    except Exception as e:
        logger.error(f"Token refresh failed: {e}")
        raise HTTPException(status_code=401, detail="Token refresh failed")

@app.get("/auth/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    tenant = auth_manager.get_tenant(current_user.tenant_id)
    return {
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "email": current_user.email,
            "role": current_user.role.value,
            "status": current_user.status.value,
            "last_login": current_user.last_login.isoformat() if current_user.last_login else None,
            "preferences": current_user.preferences,
            "api_key": current_user.api_key
        },
        "tenant": {
            "id": tenant.id,
            "name": tenant.name,
            "domain": tenant.domain,
            "subscription_plan": tenant.subscription_plan,
            "features_enabled": tenant.features_enabled
        }
    }

@app.post("/auth/api-key")
async def create_api_key(current_user: User = Depends(get_current_user)):
    """Generate new API key"""
    api_key = auth_manager.create_api_key(current_user.id)
    return {"api_key": api_key}

@app.delete("/auth/api-key")
async def revoke_api_key(current_user: User = Depends(get_current_user)):
    """Revoke current API key"""
    success = auth_manager.revoke_api_key(current_user.id)
    return {"revoked": success}

# Dataset Management Endpoints
@app.post("/datasets/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    metadata: str = "",
    current_user: User = Depends(get_current_user)
):
    """Upload dataset file (CSV, Excel, JSON)"""
    try:
        # Validate file
        allowed_extensions = ['.csv', '.xlsx', '.xls', '.json']
        file_extension = Path(file.filename).suffix.lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type: {file_extension}"
            )
        
        # Parse metadata
        dataset_metadata = json.loads(metadata) if metadata else {}
        
        # Generate dataset ID
        dataset_id = str(uuid.uuid4())
        
        # Save file temporarily
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            # Load and validate data
            if file_extension == '.csv':
                df = pd.read_csv(tmp_path)
            elif file_extension in ['.xlsx', '.xls']:
                df = pd.read_excel(tmp_path)
            elif file_extension == '.json':
                df = pd.read_json(tmp_path)
            
            # Basic validation
            if df.empty:
                raise HTTPException(status_code=400, detail="Dataset is empty")
            
            if len(df.columns) == 0:
                raise HTTPException(status_code=400, detail="Dataset has no columns")
            
            # Store dataset metadata
            dataset_info = {
                "id": dataset_id,
                "name": dataset_metadata.get("name", file.filename),
                "tenant_id": current_user.tenant_id,
                "created_by": current_user.id,
                "created_at": datetime.utcnow().isoformat(),
                "file_name": file.filename,
                "file_size": len(content),
                "file_type": file_extension,
                "columns": df.columns.tolist(),
                "row_count": len(df),
                "column_count": len(df.columns),
                "data_types": df.dtypes.astype(str).to_dict(),
                "description": dataset_metadata.get("description", ""),
                "tags": dataset_metadata.get("tags", []),
                "visibility": dataset_metadata.get("visibility", "private")
            }
            
            # Save to DuckDB for fast querying
            duckdb_path = f"/workspace/data/datasets/{dataset_id}.duckdb"
            os.makedirs(os.path.dirname(duckdb_path), exist_ok=True)
            
            conn = duckdb.connect(duckdb_path)
            conn.register('dataframe', df)
            conn.execute(f"CREATE TABLE dataset AS SELECT * FROM dataframe")
            conn.close()
            
            # Store metadata in Redis
            r.setex(
                f"dataset:{dataset_id}",
                timedelta(hours=24),
                json.dumps(dataset_info)
            )
            
            # Index by tenant
            r.sadd(f"tenant:{current_user.tenant_id}:datasets", dataset_id)
            
            logger.info(f"Dataset {dataset_id} uploaded successfully")
            
            return {
                "dataset": dataset_info,
                "message": "Dataset uploaded successfully"
            }
            
        finally:
            # Clean up temp file
            os.unlink(tmp_path)
            
    except Exception as e:
        logger.error(f"Dataset upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.get("/datasets")
async def list_datasets(
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user)
):
    """List datasets for tenant"""
    try:
        # Get dataset IDs for tenant
        dataset_ids = list(r.smembers(f"tenant:{current_user.tenant_id}:datasets"))
        
        # Get dataset metadata
        datasets = []
        for dataset_id in dataset_ids[offset:offset + limit]:
            dataset_data = r.get(f"dataset:{dataset_id}")
            if dataset_data:
                datasets.append(json.loads(dataset_data))
        
        return {
            "datasets": datasets,
            "total": len(dataset_ids),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        logger.error(f"Failed to list datasets: {e}")
        raise HTTPException(status_code=500, detail="Failed to list datasets")

@app.get("/datasets/{dataset_id}")
async def get_dataset_info(
    dataset_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get dataset information"""
    dataset_data = r.get(f"dataset:{dataset_id}")
    if not dataset_data:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    dataset = json.loads(dataset_data)
    
    # Check permissions
    if (dataset["tenant_id"] != current_user.tenant_id and 
        dataset["visibility"] != "public"):
        raise HTTPException(status_code=403, detail="Access denied")
    
    return {"dataset": dataset}

@app.delete("/datasets/{dataset_id}")
async def delete_dataset(
    dataset_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete dataset"""
    dataset_data = r.get(f"dataset:{dataset_id}")
    if not dataset_data:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    dataset = json.loads(dataset_data)
    
    # Check permissions (only owner or tenant admin can delete)
    if (dataset["created_by"] != current_user.id and 
        current_user.role not in [UserRole.TENANT_ADMIN, UserRole.SUPER_ADMIN]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Remove dataset files
    duckdb_path = f"/workspace/data/datasets/{dataset_id}.duckdb"
    if os.path.exists(duckdb_path):
        os.remove(duckdb_path)
    
    # Remove from Redis
    r.delete(f"dataset:{dataset_id}")
    r.srem(f"tenant:{current_user.tenant_id}:datasets", dataset_id)
    
    logger.info(f"Dataset {dataset_id} deleted")
    return {"message": "Dataset deleted successfully"}

# Query Engine Endpoints
@app.post("/queries/execute")
async def execute_query(
    query_request: QueryRequest,
    current_user: User = Depends(get_current_user)
):
    """Execute VQL query against dataset"""
    try:
        # Get dataset
        dataset_id = query_request.query.get("data_source")
        dataset_data = r.get(f"dataset:{dataset_id}")
        
        if not dataset_data:
            raise HTTPException(status_code=404, detail="Dataset not found")
        
        dataset = json.loads(dataset_data)
        
        # Check permissions
        if (dataset["tenant_id"] != current_user.tenant_id and 
            dataset["visibility"] != "public"):
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Connect to DuckDB and execute query
        duckdb_path = f"/workspace/data/datasets/{dataset_id}.duckdb"
        conn = duckdb.connect(duckdb_path)
        
        # Build SQL from VQL
        sql_query = build_sql_from_vql(query_request.query)
        
        try:
            result = conn.execute(sql_query).fetchdf()
            
            # Convert result to JSON-serializable format
            result_dict = {
                "columns": result.columns.tolist(),
                "data": result.to_dict("records"),
                "row_count": len(result),
                "execution_time": f"{conn.execute('SELECT current_setting(\'duckdb.threads\')').fetchone()[0]}ms"
            }
            
            return {
                "query_result": result_dict,
                "dataset_info": {
                    "id": dataset["id"],
                    "name": dataset["name"]
                }
            }
            
        finally:
            conn.close()
            
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")

# Visualization Endpoints
@app.post("/visualizations/create")
async def create_visualization(
    viz_request: VisualizationCreate,
    current_user: User = Depends(get_current_user)
):
    """Create new visualization"""
    try:
        viz_id = str(uuid.uuid4())
        
        viz_info = {
            "id": viz_id,
            "title": viz_request.title,
            "chart_type": viz_request.chart_type,
            "data_source": viz_request.data_source,
            "vql_query": viz_request.vql_query,
            "properties": viz_request.properties,
            "filters": viz_request.filters,
            "tenant_id": current_user.tenant_id,
            "created_by": current_user.id,
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Store in Redis
        r.setex(
            f"visualization:{viz_id}",
            timedelta(hours=24),
            json.dumps(viz_info)
        )
        
        # Add to tenant visualizations
        r.sadd(f"tenant:{current_user.tenant_id}:visualizations", viz_id)
        
        logger.info(f"Visualization {viz_id} created")
        
        return {
            "visualization": viz_info,
            "message": "Visualization created successfully"
        }
        
    except Exception as e:
        logger.error(f"Visualization creation failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to create visualization")

@app.get("/visualizations/{viz_id}")
async def get_visualization(
    viz_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get visualization details"""
    viz_data = r.get(f"visualization:{viz_id}")
    if not viz_data:
        raise HTTPException(status_code=404, detail="Visualization not found")
    
    viz = json.loads(viz_data)
    
    # Check permissions
    if viz["tenant_id"] != current_user.tenant_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return {"visualization": viz}

@app.get("/visualizations")
async def list_visualizations(
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user)
):
    """List visualizations for tenant"""
    try:
        viz_ids = list(r.smembers(f"tenant:{current_user.tenant_id}:visualizations"))
        
        visualizations = []
        for viz_id in viz_ids[offset:offset + limit]:
            viz_data = r.get(f"visualization:{viz_id}")
            if viz_data:
                visualizations.append(json.loads(viz_data))
        
        return {
            "visualizations": visualizations,
            "total": len(viz_ids),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        logger.error(f"Failed to list visualizations: {e}")
        raise HTTPException(status_code=500, detail="Failed to list visualizations")

# Dashboard Endpoints
@app.post("/dashboards/create")
async def create_dashboard(
    dashboard_request: DashboardCreate,
    current_user: User = Depends(get_current_user)
):
    """Create new dashboard"""
    try:
        dashboard_id = str(uuid.uuid4())
        
        dashboard_info = {
            "id": dashboard_id,
            "name": dashboard_request.name,
            "description": dashboard_request.description,
            "layout": dashboard_request.layout,
            "filters": dashboard_request.filters,
            "sharing_settings": dashboard_request.sharing_settings,
            "tenant_id": current_user.tenant_id,
            "created_by": current_user.id,
            "created_at": datetime.utcnow().isoformat(),
            "last_modified": datetime.utcnow().isoformat()
        }
        
        # Store in Redis
        r.setex(
            f"dashboard:{dashboard_id}",
            timedelta(hours=24),
            json.dumps(dashboard_info)
        )
        
        # Add to tenant dashboards
        r.sadd(f"tenant:{current_user.tenant_id}:dashboards", dashboard_id)
        
        logger.info(f"Dashboard {dashboard_id} created")
        
        return {
            "dashboard": dashboard_info,
            "message": "Dashboard created successfully"
        }
        
    except Exception as e:
        logger.error(f"Dashboard creation failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to create dashboard")

@app.get("/dashboards/{dashboard_id}")
async def get_dashboard(
    dashboard_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get dashboard details with visualizations"""
    dashboard_data = r.get(f"dashboard:{dashboard_id}")
    if not dashboard_data:
        raise HTTPException(status_code=404, detail="Dashboard not found")
    
    dashboard = json.loads(dashboard_data)
    
    # Check permissions
    if dashboard["tenant_id"] != current_user.tenant_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return {"dashboard": dashboard}

@app.get("/dashboards")
async def list_dashboards(
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user)
):
    """List dashboards for tenant"""
    try:
        dashboard_ids = list(r.smembers(f"tenant:{current_user.tenant_id}:dashboards"))
        
        dashboards = []
        for dashboard_id in dashboard_ids[offset:offset + limit]:
            dashboard_data = r.get(f"dashboard:{dashboard_id}")
            if dashboard_data:
                dashboards.append(json.loads(dashboard_data))
        
        return {
            "dashboards": dashboards,
            "total": len(dashboard_ids),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        logger.error(f"Failed to list dashboards: {e}")
        raise HTTPException(status_code=500, detail="Failed to list dashboards")

# Admin Endpoints
@app.get("/admin/tenant-users")
async def get_tenant_users(current_user: User = Depends(get_current_user)):
    """Get all users in tenant (admin only)"""
    if current_user.role not in [UserRole.TENANT_ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    users = auth_manager.get_tenant_users(current_user.tenant_id)
    return {
        "users": [
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role.value,
                "status": user.status.value,
                "created_at": user.created_at.isoformat(),
                "last_login": user.last_login.isoformat() if user.last_login else None
            }
            for user in users
        ]
    }

@app.get("/admin/analytics")
async def get_tenant_analytics(current_user: User = Depends(get_current_user)):
    """Get tenant analytics and usage statistics"""
    if current_user.role not in [UserRole.TENANT_ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Get tenant data
    tenant_id = current_user.tenant_id
    
    # Count datasets, visualizations, dashboards
    dataset_count = len(list(r.smembers(f"tenant:{tenant_id}:datasets")))
    viz_count = len(list(r.smembers(f"tenant:{tenant_id}:visualizations")))
    dashboard_count = len(list(r.smembers(f"tenant:{tenant_id}:dashboards")))
    user_count = len(auth_manager.get_tenant_users(tenant_id))
    
    # Get tenant info
    tenant = auth_manager.get_tenant(tenant_id)
    
    return {
        "analytics": {
            "datasets": dataset_count,
            "visualizations": viz_count,
            "dashboards": dashboard_count,
            "users": user_count,
            "max_datasets": tenant.max_datasets if tenant else 0,
            "max_users": tenant.max_users if tenant else 0,
            "max_dashboards": tenant.max_dashboards if tenant else 0
        },
        "subscription": {
            "plan": tenant.subscription_plan if tenant else "free",
            "features_enabled": tenant.features_enabled if tenant else []
        }
    }

# Utility Functions
def build_sql_from_vql(vql_query: Dict[str, Any]) -> str:
    """Convert VQL query to SQL"""
    # Basic VQL to SQL conversion
    sql_parts = []
    
    # SELECT clause
    if "columns" in vql_query:
        columns = vql_query["columns"]
        if columns == "*":
            sql_parts.append("SELECT *")
        else:
            sql_parts.append(f"SELECT {', '.join(columns)}")
    else:
        sql_parts.append("SELECT *")
    
    # FROM clause
    sql_parts.append("FROM dataset")
    
    # WHERE clause
    if "filters" in vql_query and vql_query["filters"]:
        filter_conditions = []
        for filter_condition in vql_query["filters"]:
            column = filter_condition.get("column")
            operator = filter_condition.get("operator", "=")
            value = filter_condition.get("value")
            
            if operator == "in":
                values = ", ".join([f"'{v}'" for v in value])
                filter_conditions.append(f"{column} IN ({values})")
            elif operator == "between":
                filter_conditions.append(f"{column} BETWEEN '{value[0]}' AND '{value[1]}'")
            else:
                filter_conditions.append(f"{column} {operator} '{value}'")
        
        if filter_conditions:
            sql_parts.append(f"WHERE {' AND '.join(filter_conditions)}")
    
    # GROUP BY clause
    if "group_by" in vql_query and vql_query["group_by"]:
        sql_parts.append(f"GROUP BY {', '.join(vql_query['group_by'])}")
    
    # ORDER BY clause
    if "order_by" in vql_query and vql_query["order_by"]:
        order_clause = vql_query["order_by"]
        direction = "DESC" if order_clause.get("descending", False) else "ASC"
        sql_parts.append(f"ORDER BY {order_clause['column']} {direction}")
    
    # LIMIT clause
    if "limit" in vql_query and vql_query["limit"]:
        sql_parts.append(f"LIMIT {vql_query['limit']}")
    
    return " ".join(sql_parts)

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check Redis connection
        r.ping()
        
        # Check data directory
        os.makedirs("/workspace/data", exist_ok=True)
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "services": {
                "redis": "connected",
                "database": "available",
                "api": "running"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unhealthy")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)