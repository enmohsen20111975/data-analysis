"""
PowerPy Phase 4 - API Marketplace & Rate Limiting System
REST API with comprehensive rate limiting, documentation, and marketplace features
"""

import asyncio
import time
import json
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import hashlib
import secrets
import uuid
from pathlib import Path

# API Framework
from fastapi import FastAPI, HTTPException, Depends, Request, Response, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi
import uvicorn

# Rate Limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

# API Documentation
from pydantic import BaseModel, Field
import markdown

# Database (SQLite for this example)
import sqlite3
import threading

# External API integration
import httpx
from jose import JWTError, jwt

# Configure logging
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class APIPlan(Enum):
    """API subscription plans"""
    FREE = "free"
    BASIC = "basic"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"

class RateLimitType(Enum):
    """Types of rate limiting"""
    PER_USER = "per_user"
    PER_API_KEY = "per_api_key"
    PER_IP = "per_ip"
    GLOBAL = "global"

@dataclass
class APIKey:
    """API key information"""
    key_id: str
    key_hash: str
    user_id: str
    plan: APIPlan
    permissions: List[str]
    created_at: datetime = field(default_factory=datetime.now)
    last_used: Optional[datetime] = None
    usage_count: int = 0
    rate_limits: Dict[str, int] = field(default_factory=dict)  # endpoint -> requests per minute
    expires_at: Optional[datetime] = None
    revoked: bool = False

@dataclass
class APIEndpoint:
    """API endpoint configuration"""
    endpoint_id: str
    path: str
    method: str
    description: str
    category: str
    rate_limit: int = 100  # requests per minute
    requires_auth: bool = True
    permissions_required: List[str] = field(default_factory=list)
    example_request: Dict[str, Any] = field(default_factory=dict)
    example_response: Dict[str, Any] = field(default_factory=dict)
    parameters: List[Dict[str, Any]] = field(default_factory=list)
    response_schema: Dict[str, Any] = field(default_factory=dict)

@dataclass
class APICall:
    """API call record"""
    call_id: str
    api_key_id: str
    endpoint: str
    method: str
    timestamp: datetime = field(default_factory=datetime.now)
    status_code: int
    response_time: float
    user_agent: str = ""
    ip_address: str = ""
    request_size: int = 0
    response_size: int = 0
    error_message: Optional[str] = None

class APIDatabase:
    """Database management for API marketplace"""
    
    def __init__(self, db_path: str = "api_marketplace.db"):
        self.db_path = db_path
        self.lock = threading.Lock()
        self._init_database()
    
    def _init_database(self):
        """Initialize API marketplace database"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # API keys table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS api_keys (
                        key_id TEXT PRIMARY KEY,
                        key_hash TEXT NOT NULL UNIQUE,
                        user_id TEXT NOT NULL,
                        plan TEXT NOT NULL,
                        permissions TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_used TIMESTAMP,
                        usage_count INTEGER DEFAULT 0,
                        rate_limits TEXT,
                        expires_at TIMESTAMP,
                        revoked BOOLEAN DEFAULT FALSE
                    )
                ''')
                
                # API endpoints table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS api_endpoints (
                        endpoint_id TEXT PRIMARY KEY,
                        path TEXT NOT NULL UNIQUE,
                        method TEXT NOT NULL,
                        description TEXT,
                        category TEXT,
                        rate_limit INTEGER DEFAULT 100,
                        requires_auth BOOLEAN DEFAULT TRUE,
                        permissions_required TEXT,
                        example_request TEXT,
                        example_response TEXT,
                        parameters TEXT,
                        response_schema TEXT
                    )
                ''')
                
                # API calls table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS api_calls (
                        call_id TEXT PRIMARY KEY,
                        api_key_id TEXT NOT NULL,
                        endpoint TEXT NOT NULL,
                        method TEXT NOT NULL,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        status_code INTEGER,
                        response_time REAL,
                        user_agent TEXT,
                        ip_address TEXT,
                        request_size INTEGER,
                        response_size INTEGER,
                        error_message TEXT,
                        FOREIGN KEY (api_key_id) REFERENCES api_keys (key_id)
                    )
                ''')
                
                # API plans table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS api_plans (
                        plan_name TEXT PRIMARY KEY,
                        description TEXT,
                        price_monthly REAL,
                        requests_per_month INTEGER,
                        rate_limit_per_minute INTEGER,
                        features TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # User API usage table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS api_usage (
                        usage_id TEXT PRIMARY KEY,
                        user_id TEXT NOT NULL,
                        month_year TEXT NOT NULL,
                        requests_made INTEGER DEFAULT 0,
                        data_transferred INTEGER DEFAULT 0,
                        unique_endpoints INTEGER DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # API subscriptions table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS api_subscriptions (
                        subscription_id TEXT PRIMARY KEY,
                        user_id TEXT NOT NULL,
                        plan_name TEXT NOT NULL,
                        status TEXT NOT NULL,
                        start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        end_date TIMESTAMP,
                        next_billing_date TIMESTAMP,
                        amount REAL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (plan_name) REFERENCES api_plans (plan_name)
                    )
                ''')
                
                conn.commit()
                conn.close()
                logger.info("API marketplace database initialized")
                
                # Initialize default plans
                self._init_default_plans()
                
        except Exception as e:
            logger.error(f"Failed to initialize API marketplace database: {e}")
            raise
    
    def _init_default_plans(self):
        """Initialize default API plans"""
        default_plans = [
            {
                'plan_name': 'free',
                'description': 'Free tier with basic API access',
                'price_monthly': 0.0,
                'requests_per_month': 1000,
                'rate_limit_per_minute': 10,
                'features': json.dumps(['basic_endpoints', 'json_responses'])
            },
            {
                'plan_name': 'basic',
                'description': 'Basic plan for small applications',
                'price_monthly': 29.99,
                'requests_per_month': 10000,
                'rate_limit_per_minute': 100,
                'features': json.dumps(['all_endpoints', 'json_responses', 'basic_support'])
            },
            {
                'plan_name': 'professional',
                'description': 'Professional plan for growing businesses',
                'price_monthly': 99.99,
                'requests_per_month': 100000,
                'rate_limit_per_minute': 500,
                'features': json.dumps(['all_endpoints', 'custom_fields', 'priority_support', 'webhooks'])
            },
            {
                'plan_name': 'enterprise',
                'description': 'Enterprise plan with full features',
                'price_monthly': 299.99,
                'requests_per_month': 1000000,
                'rate_limit_per_minute': 2000,
                'features': json.dumps(['all_endpoints', 'custom_integrations', 'dedicated_support', 'sla_guarantee'])
            }
        ]
        
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for plan in default_plans:
                cursor.execute('''
                    INSERT OR IGNORE INTO api_plans
                    (plan_name, description, price_monthly, requests_per_month, rate_limit_per_minute, features)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    plan['plan_name'], plan['description'], plan['price_monthly'],
                    plan['requests_per_month'], plan['rate_limit_per_minute'], plan['features']
                ))
            
            conn.commit()
            conn.close()
    
    def create_api_key(self, user_id: str, plan: APIPlan, permissions: List[str] = None) -> APIKey:
        """Create new API key"""
        try:
            key_id = str(uuid.uuid4())
            key_value = f"pp_{secrets.token_urlsafe(32)}"
            key_hash = hashlib.sha256(key_value.encode()).hexdigest()
            
            api_key = APIKey(
                key_id=key_id,
                key_hash=key_hash,
                user_id=user_id,
                plan=plan,
                permissions=permissions or []
            )
            
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO api_keys
                    (key_id, key_hash, user_id, plan, permissions)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    api_key.key_id, api_key.key_hash, api_key.user_id,
                    api_key.plan.value, json.dumps(api_key.permissions)
                ))
                
                conn.commit()
                conn.close()
            
            logger.info(f"Created API key for user {user_id}")
            return api_key, key_value  # Return both the key object and plain key
            
        except Exception as e:
            logger.error(f"Failed to create API key: {e}")
            raise
    
    def verify_api_key(self, api_key_value: str) -> Optional[APIKey]:
        """Verify API key and return key object"""
        try:
            key_hash = hashlib.sha256(api_key_value.encode()).hexdigest()
            
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM api_keys WHERE key_hash = ? AND revoked = FALSE
                ''', (key_hash,))
                
                row = cursor.fetchone()
                conn.close()
                
                if row:
                    return APIKey(
                        key_id=row[0],
                        key_hash=row[1],
                        user_id=row[2],
                        plan=APIPlan(row[3]),
                        permissions=json.loads(row[4] or "[]"),
                        created_at=datetime.fromisoformat(row[5]),
                        last_used=datetime.fromisoformat(row[6]) if row[6] else None,
                        usage_count=row[7],
                        rate_limits=json.loads(row[8] or "{}"),
                        expires_at=datetime.fromisoformat(row[9]) if row[9] else None,
                        revoked=bool(row[10])
                    )
                
                return None
                
        except Exception as e:
            logger.error(f"Failed to verify API key: {e}")
            return None
    
    def update_api_key_usage(self, key_id: str):
        """Update API key usage statistics"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    UPDATE api_keys 
                    SET usage_count = usage_count + 1, last_used = CURRENT_TIMESTAMP
                    WHERE key_id = ?
                ''', (key_id,))
                
                conn.commit()
                conn.close()
                
        except Exception as e:
            logger.error(f"Failed to update API key usage: {e}")
    
    def record_api_call(self, call: APICall):
        """Record API call in database"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO api_calls
                    (call_id, api_key_id, endpoint, method, status_code, response_time,
                     user_agent, ip_address, request_size, response_size, error_message)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    call.call_id, call.api_key_id, call.endpoint, call.method,
                    call.status_code, call.response_time, call.user_agent,
                    call.ip_address, call.request_size, call.response_size, call.error_message
                ))
                
                conn.commit()
                conn.close()
                
        except Exception as e:
            logger.error(f"Failed to record API call: {e}")
    
    def get_api_analytics(self, user_id: str, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get API usage analytics for user"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Total calls
                cursor.execute('''
                    SELECT COUNT(*), AVG(response_time), SUM(request_size), SUM(response_size)
                    FROM api_calls ac
                    JOIN api_keys ak ON ac.api_key_id = ak.key_id
                    WHERE ak.user_id = ? AND ac.timestamp BETWEEN ? AND ?
                ''', (user_id, start_date, end_date))
                
                stats_row = cursor.fetchone()
                
                # Calls by endpoint
                cursor.execute('''
                    SELECT ac.endpoint, COUNT(*) as call_count, AVG(response_time) as avg_response_time
                    FROM api_calls ac
                    JOIN api_keys ak ON ac.api_key_id = ak.key_id
                    WHERE ak.user_id = ? AND ac.timestamp BETWEEN ? AND ?
                    GROUP BY ac.endpoint
                    ORDER BY call_count DESC
                ''', (user_id, start_date, end_date))
                
                endpoint_stats = cursor.fetchall()
                
                # Error rate by status code
                cursor.execute('''
                    SELECT ac.status_code, COUNT(*) as error_count
                    FROM api_calls ac
                    JOIN api_keys ak ON ac.api_key_id = ak.key_id
                    WHERE ak.user_id = ? AND ac.timestamp BETWEEN ? AND ? AND ac.status_code >= 400
                    GROUP BY ac.status_code
                ''', (user_id, start_date, end_date))
                
                error_stats = cursor.fetchall()
                
                conn.close()
                
                return {
                    'total_calls': stats_row[0] or 0,
                    'avg_response_time': stats_row[1] or 0.0,
                    'total_request_size': stats_row[2] or 0,
                    'total_response_size': stats_row[3] or 0,
                    'calls_by_endpoint': [
                        {
                            'endpoint': row[0],
                            'call_count': row[1],
                            'avg_response_time': row[2]
                        } for row in endpoint_stats
                    ],
                    'error_statistics': [
                        {
                            'status_code': row[0],
                            'error_count': row[1]
                        } for row in error_stats
                    ]
                }
                
        except Exception as e:
            logger.error(f"Failed to get API analytics: {e}")
            return {}

class RateLimiter:
    """Advanced rate limiting system"""
    
    def __init__(self, db: APIDatabase):
        self.db = db
        self.redis_client = None  # In production, use Redis for distributed rate limiting
        self.local_cache = {}  # Fallback to local cache
    
    def check_rate_limit(self, api_key: APIKey, endpoint: str, client_ip: str) -> bool:
        """Check if request is within rate limits"""
        try:
            # Get rate limit for this endpoint
            rate_limit = self._get_rate_limit(api_key, endpoint)
            
            # Check global rate limit
            if not self._check_sliding_window(f"global_{endpoint}", rate_limit, window_minutes=1):
                return False
            
            # Check per-user rate limit
            if not self._check_sliding_window(f"user_{api_key.user_id}_{endpoint}", rate_limit, window_minutes=1):
                return False
            
            # Check per-API-key rate limit
            if not self._check_sliding_window(f"key_{api_key.key_id}_{endpoint}", rate_limit, window_minutes=1):
                return False
            
            # Check per-IP rate limit (additional security)
            ip_rate_limit = min(rate_limit // 2, 50)  # IP gets half the rate limit
            if not self._check_sliding_window(f"ip_{client_ip}_{endpoint}", ip_rate_limit, window_minutes=1):
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Rate limit check failed: {e}")
            return False
    
    def _get_rate_limit(self, api_key: APIKey, endpoint: str) -> int:
        """Get rate limit for API key and endpoint"""
        # Check custom rate limits for this key
        if endpoint in api_key.rate_limits:
            return api_key.rate_limits[endpoint]
        
        # Get rate limit based on plan
        plan_limits = {
            APIPlan.FREE: 10,
            APIPlan.BASIC: 100,
            APIPlan.PROFESSIONAL: 500,
            APIPlan.ENTERPRISE: 2000
        }
        
        return plan_limits.get(api_key.plan, 10)
    
    def _check_sliding_window(self, identifier: str, limit: int, window_minutes: int = 1) -> bool:
        """Check rate limit using sliding window algorithm"""
        try:
            window_seconds = window_minutes * 60
            current_time = time.time()
            window_start = current_time - window_seconds
            
            # In production, use Redis
            # For now, use local cache
            if identifier not in self.local_cache:
                self.local_cache[identifier] = []
            
            # Remove old requests outside window
            self.local_cache[identifier] = [
                req_time for req_time in self.local_cache[identifier] 
                if req_time > window_start
            ]
            
            # Check if under limit
            if len(self.local_cache[identifier]) >= limit:
                return False
            
            # Add current request
            self.local_cache[identifier].append(current_time)
            return True
            
        except Exception as e:
            logger.error(f"Sliding window check failed: {e}")
            return False

class APIMarketplaceServer:
    """Main API Marketplace server"""
    
    def __init__(self):
        self.app = FastAPI(
            title="PowerPy API Marketplace",
            description="Enterprise-grade Business Intelligence API with rate limiting and marketplace features",
            version="4.0.0",
            docs_url="/api/docs",
            redoc_url="/api/redoc"
        )
        
        self.db = APIDatabase()
        self.rate_limiter = RateLimiter(self.db)
        self.security = HTTPBearer(auto_error=False)
        
        # Add middleware
        self._setup_middleware()
        
        # Add rate limiting
        self._setup_rate_limiting()
        
        # Setup routes
        self._setup_routes()
    
    def _setup_middleware(self):
        """Setup FastAPI middleware"""
        # CORS
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],  # Configure appropriately for production
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Trusted hosts (security)
        self.app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=["localhost", "127.0.0.1", "*.powerpy.com"]
        )
        
        # SlowAPI middleware
        self.app.add_middleware(SlowAPIMiddleware)
    
    def _setup_rate_limiting(self):
        """Setup rate limiting"""
        self.app.state.limiter = Limiter(key_func=get_remote_address)
        self.app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    
    def _setup_routes(self):
        """Setup API routes"""
        
        @self.app.get("/api/health")
        async def health_check():
            """Health check endpoint"""
            return {
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "version": "4.0.0"
            }
        
        @self.app.post("/api/auth/api-keys")
        async def create_api_key(
            request: Request,
            plan: APIPlan = APIPlan.FREE,
            permissions: List[str] = None,
            current_user: str = Depends(self._get_current_user)
        ):
            """Create new API key"""
            try:
                api_key, key_value = self.db.create_api_key(current_user, plan, permissions)
                
                return {
                    "key_id": api_key.key_id,
                    "api_key": key_value,
                    "plan": api_key.plan.value,
                    "permissions": api_key.permissions,
                    "rate_limit": self.rate_limiter._get_rate_limit(api_key, "default"),
                    "created_at": api_key.created_at.isoformat()
                }
                
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/api/auth/api-keys")
        async def list_api_keys(current_user: str = Depends(self._get_current_user)):
            """List user's API keys"""
            # This would need to be implemented to query the database
            return {"message": "API keys listing endpoint"}
        
        @self.app.get("/api/v1/datasets")
        async def get_datasets(
            request: Request,
            api_key: str = Depends(self._verify_api_key)
        ):
            """Get available datasets"""
            start_time = time.time()
            
            try:
                if not self.rate_limiter.check_rate_limit(api_key, "datasets", request.client.host):
                    raise HTTPException(status_code=429, detail="Rate limit exceeded")
                
                # Simulate dataset response
                datasets = [
                    {
                        "id": "sales_2024",
                        "name": "Sales Data 2024",
                        "description": "Complete sales data for 2024",
                        "records": 50000,
                        "size_mb": 125.5,
                        "last_updated": "2024-11-15T10:30:00Z"
                    },
                    {
                        "id": "customer_metrics",
                        "name": "Customer Metrics",
                        "description": "Customer behavior and metrics",
                        "records": 25000,
                        "size_mb": 67.2,
                        "last_updated": "2024-11-14T15:45:00Z"
                    }
                ]
                
                # Record API call
                self._record_api_call(
                    api_key, "datasets", "GET", 200, time.time() - start_time,
                    request.headers.get("user-agent", ""), request.client.host
                )
                
                return {
                    "datasets": datasets,
                    "total": len(datasets),
                    "api_version": "v1"
                }
                
            except HTTPException:
                raise
            except Exception as e:
                self._record_api_call(
                    api_key, "datasets", "GET", 500, time.time() - start_time,
                    request.headers.get("user-agent", ""), request.client.host,
                    error_message=str(e)
                )
                raise HTTPException(status_code=500, detail="Internal server error")
        
        @self.app.post("/api/v1/query")
        async def execute_query(
            request: Request,
            query_data: dict,
            api_key: str = Depends(self._verify_api_key)
        ):
            """Execute VQL query"""
            start_time = time.time()
            
            try:
                if not self.rate_limiter.check_rate_limit(api_key, "query", request.client.host):
                    raise HTTPException(status_code=429, detail="Rate limit exceeded")
                
                # Simulate query execution
                query_result = {
                    "query_id": str(uuid.uuid4()),
                    "status": "completed",
                    "execution_time": 0.25,
                    "rows_returned": 150,
                    "columns": ["date", "region", "sales", "quantity"],
                    "data": [
                        ["2024-01-15", "North", 12500.50, 25],
                        ["2024-01-16", "South", 8900.25, 18],
                        ["2024-01-17", "East", 15200.75, 32]
                    ],
                    "metadata": {
                        "query_type": "aggregation",
                        "table_scanned": "sales_data",
                        "rows_scanned": 50000
                    }
                }
                
                # Record API call
                self._record_api_call(
                    api_key, "query", "POST", 200, time.time() - start_time,
                    request.headers.get("user-agent", ""), request.client.host
                )
                
                return query_result
                
            except HTTPException:
                raise
            except Exception as e:
                self._record_api_call(
                    api_key, "query", "POST", 500, time.time() - start_time,
                    request.headers.get("user-agent", ""), request.client.host,
                    error_message=str(e)
                )
                raise HTTPException(status_code=500, detail="Query execution failed")
        
        @self.app.get("/api/v1/analytics/usage")
        async def get_usage_analytics(
            request: Request,
            start_date: Optional[str] = None,
            end_date: Optional[str] = None,
            api_key: str = Depends(self._verify_api_key)
        ):
            """Get API usage analytics"""
            start_time = time.time()
            
            try:
                # Default date range: last 30 days
                if not end_date:
                    end_date = datetime.now()
                else:
                    end_date = datetime.fromisoformat(end_date)
                
                if not start_date:
                    start_date = end_date - timedelta(days=30)
                else:
                    start_date = datetime.fromisoformat(start_date)
                
                analytics = self.db.get_api_analytics(api_key.user_id, start_date, end_date)
                
                # Record API call
                self._record_api_call(
                    api_key, "analytics/usage", "GET", 200, time.time() - start_time,
                    request.headers.get("user-agent", ""), request.client.host
                )
                
                return analytics
                
            except Exception as e:
                self._record_api_call(
                    api_key, "analytics/usage", "GET", 500, time.time() - start_time,
                    request.headers.get("user-agent", ""), request.client.host,
                    error_message=str(e)
                )
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/api/docs/endpoints")
        async def get_api_documentation():
            """Get API endpoints documentation"""
            endpoints = [
                {
                    "path": "/api/v1/datasets",
                    "method": "GET",
                    "description": "Get available datasets",
                    "category": "data",
                    "rate_limit": 100,
                    "requires_auth": True,
                    "parameters": [
                        {"name": "limit", "type": "integer", "description": "Maximum number of datasets to return"},
                        {"name": "offset", "type": "integer", "description": "Number of datasets to skip"}
                    ]
                },
                {
                    "path": "/api/v1/query",
                    "method": "POST",
                    "description": "Execute VQL query",
                    "category": "analytics",
                    "rate_limit": 60,
                    "requires_auth": True,
                    "parameters": [
                        {"name": "query", "type": "object", "description": "VQL query object"}
                    ]
                }
            ]
            
            return {
                "endpoints": endpoints,
                "total": len(endpoints),
                "documentation_version": "1.0"
            }
    
    async def _verify_api_key(self, request: Request) -> APIKey:
        """Verify API key from request"""
        try:
            # Try to get API key from header
            api_key_value = request.headers.get("X-API-Key")
            
            # Try to get from Bearer token
            if not api_key_value:
                authorization = request.headers.get("Authorization")
                if authorization and authorization.startswith("Bearer "):
                    api_key_value = authorization[7:]
            
            if not api_key_value:
                raise HTTPException(status_code=401, detail="API key required")
            
            # Verify key
            api_key = self.db.verify_api_key(api_key_value)
            if not api_key:
                raise HTTPException(status_code=401, detail="Invalid API key")
            
            if api_key.revoked:
                raise HTTPException(status_code=401, detail="API key revoked")
            
            if api_key.expires_at and api_key.expires_at < datetime.now():
                raise HTTPException(status_code=401, detail="API key expired")
            
            return api_key
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail="Authentication failed")
    
    def _record_api_call(
        self,
        api_key: APIKey,
        endpoint: str,
        method: str,
        status_code: int,
        response_time: float,
        user_agent: str,
        ip_address: str,
        error_message: Optional[str] = None,
        request_size: int = 0,
        response_size: int = 0
    ):
        """Record API call in database"""
        try:
            call = APICall(
                call_id=str(uuid.uuid4()),
                api_key_id=api_key.key_id,
                endpoint=endpoint,
                method=method,
                status_code=status_code,
                response_time=response_time,
                user_agent=user_agent,
                ip_address=ip_address,
                request_size=request_size,
                response_size=response_size,
                error_message=error_message
            )
            
            self.db.record_api_call(call)
            self.db.update_api_key_usage(api_key.key_id)
            
        except Exception as e:
            logger.error(f"Failed to record API call: {e}")
    
    async def _get_current_user(self) -> str:
        """Get current authenticated user (simplified)"""
        # In production, implement proper JWT token validation
        return "demo_user"
    
    def get_openapi_schema(self) -> dict:
        """Generate OpenAPI schema"""
        return get_openapi(
            title="PowerPy API Marketplace",
            version="4.0.0",
            description="Enterprise BI API with rate limiting and marketplace features",
            routes=self.app.routes
        )

class APIMarketplaceManager:
    """High-level API marketplace management"""
    
    def __init__(self):
        self.server = APIMarketplaceServer()
        self.db = self.server.db
    
    async def start_server(self, host: str = "0.0.0.0", port: int = 8000):
        """Start the API marketplace server"""
        try:
            logger.info(f"Starting API marketplace server on {host}:{port}")
            
            config = uvicorn.Config(
                self.server.app,
                host=host,
                port=port,
                log_level="info"
            )
            
            server = uvicorn.Server(config)
            await server.serve()
            
        except Exception as e:
            logger.error(f"Failed to start API marketplace server: {e}")
            raise
    
    def get_api_analytics_dashboard(self, user_id: str, days: int = 30) -> Dict[str, Any]:
        """Generate analytics dashboard data"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            analytics = self.db.get_api_analytics(user_id, start_date, end_date)
            
            # Add additional dashboard metrics
            dashboard_data = {
                **analytics,
                'summary': {
                    'active_api_keys': 3,  # This would be queried from database
                    'top_endpoint': analytics['calls_by_endpoint'][0]['endpoint'] if analytics['calls_by_endpoint'] else 'none',
                    'success_rate': 98.5,  # Calculate from actual data
                    'avg_daily_calls': analytics['total_calls'] / days if days > 0 else 0
                },
                'trend_data': {
                    'calls_by_day': [],  # Would be populated with actual daily data
                    'response_time_trend': [],  # Would show response time over time
                    'error_rate_trend': []  # Would show error rate over time
                },
                'recommendations': [
                    "Consider upgrading to Professional plan for higher rate limits" if analytics['total_calls'] > 8000 else None,
                    "Monitor endpoint performance for optimization opportunities" if analytics['avg_response_time'] > 1.0 else None
                ]
            }
            
            return dashboard_data
            
        except Exception as e:
            logger.error(f"Failed to generate analytics dashboard: {e}")
            raise
    
    def create_api_webhook(self, endpoint_id: str, url: str, events: List[str]) -> str:
        """Create webhook for API events"""
        webhook_id = str(uuid.uuid4())[:16]
        
        # In production, save webhook configuration to database
        logger.info(f"Created webhook {webhook_id} for endpoint {endpoint_id}")
        
        return webhook_id

# Export main classes
__all__ = [
    'APIMarketplaceManager',
    'APIMarketplaceServer',
    'APIDatabase',
    'RateLimiter',
    'APIKey',
    'APIEndpoint',
    'APICall',
    'APIPlan',
    'RateLimitType'
]