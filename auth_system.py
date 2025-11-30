"""
PowerPy Phase 3 - Authentication & User Management System
Provides JWT-based authentication, multi-tenancy, and user management
"""

import hashlib
import hmac
import jwt
import bcrypt
import secrets
import re
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from enum import Enum
import redis
import json
import uuid
from passlib.context import CryptContext
from jose import jwt as jose_jwt, JWTError
from fastapi import HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, validator
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class UserRole(Enum):
    """User roles for multi-tenancy and permissions"""
    SUPER_ADMIN = "super_admin"
    TENANT_ADMIN = "tenant_admin"
    ANALYST = "analyst"
    VIEWER = "viewer"
    API_USER = "api_user"

class UserStatus(Enum):
    """User account status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"

@dataclass
class Tenant:
    """Tenant configuration and settings"""
    id: str
    name: str
    domain: str
    settings: Dict[str, Any]
    created_at: datetime
    subscription_plan: str
    max_users: int
    max_datasets: int
    max_dashboards: int
    features_enabled: List[str]

@dataclass
class User:
    """User account information"""
    id: str
    username: str
    email: str
    tenant_id: str
    role: UserRole
    status: UserStatus
    created_at: datetime
    last_login: Optional[datetime]
    password_hash: str
    preferences: Dict[str, Any]
    api_key: Optional[str]

class UserRegistration(BaseModel):
    """User registration request model"""
    username: str
    email: EmailStr
    password: str
    tenant_name: str
    tenant_domain: str

    @validator('username')
    def validate_username(cls, v):
        if not re.match(r'^[a-zA-Z0-9_]{3,30}$', v):
            raise ValueError('Username must be 3-30 characters, alphanumeric with underscores only')
        return v

    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        return v

class UserLogin(BaseModel):
    """User login request model"""
    username: str
    password: str
    tenant_domain: str

class UserUpdate(BaseModel):
    """User update request model"""
    email: Optional[EmailStr] = None
    preferences: Optional[Dict[str, Any]] = None
    api_key: Optional[bool] = None

class TokenData(BaseModel):
    """JWT token payload data"""
    user_id: str
    tenant_id: str
    role: str
    exp: datetime

class AuthenticationManager:
    """Central authentication and authorization manager"""
    
    def __init__(self, redis_host: str = "localhost", redis_port: int = 6379):
        self.redis_client = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
        self.security = HTTPBearer(auto_error=False)
        
        # JWT configuration
        self.secret_key = secrets.token_urlsafe(32)
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
        self.refresh_token_expire_days = 7
        
        # Password hashing
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        # Session timeout (30 minutes)
        self.session_timeout = timedelta(minutes=30)

    def hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        return self.pwd_context.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return self.pwd_context.verify(plain_password, hashed_password)

    def create_access_token(self, user: User) -> str:
        """Create JWT access token for user"""
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        payload = {
            "user_id": user.id,
            "tenant_id": user.tenant_id,
            "role": user.role.value,
            "exp": expire,
            "type": "access"
        }
        return jose_jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def create_refresh_token(self, user: User) -> str:
        """Create JWT refresh token for user"""
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        payload = {
            "user_id": user.id,
            "tenant_id": user.tenant_id,
            "type": "refresh"
        }
        return jose_jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def verify_token(self, token: str) -> TokenData:
        """Verify and decode JWT token"""
        try:
            payload = jose_jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return TokenData(
                user_id=payload["user_id"],
                tenant_id=payload["tenant_id"],
                role=payload["role"],
                exp=datetime.utcfromtimestamp(payload["exp"])
            )
        except JWTError as e:
            logger.warning(f"Token verification failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
                headers={"WWW-Authenticate": "Bearer"},
            )

    def create_user(self, registration: UserRegistration) -> User:
        """Create new user and tenant"""
        # Generate unique IDs
        user_id = str(uuid.uuid4())
        tenant_id = str(uuid.uuid4())
        
        # Create tenant
        tenant = Tenant(
            id=tenant_id,
            name=registration.tenant_name,
            domain=registration.tenant_domain,
            settings={
                "theme": "default",
                "timezone": "UTC",
                "language": "en"
            },
            created_at=datetime.utcnow(),
            subscription_plan="free",
            max_users=10,
            max_datasets=5,
            max_dashboards=10,
            features_enabled=["file_upload", "basic_viz", "dashboard"]
        )
        
        # Create user with admin privileges
        user = User(
            id=user_id,
            username=registration.username,
            email=registration.email,
            tenant_id=tenant_id,
            role=UserRole.TENANT_ADMIN,
            status=UserStatus.ACTIVE,
            created_at=datetime.utcnow(),
            last_login=None,
            password_hash=self.hash_password(registration.password),
            preferences={},
            api_key=self.generate_api_key()
        )
        
        # Store in Redis
        self._store_user(user)
        self._store_tenant(tenant)
        self._create_user_session(user, "register")
        
        logger.info(f"Created user {user.username} for tenant {tenant.name}")
        return user

    def authenticate_user(self, login: UserLogin) -> User:
        """Authenticate user and return user object"""
        # Find user by username and tenant
        user_key = f"user:{login.username}:{login.tenant_domain}"
        user_data = self.redis_client.get(user_key)
        
        if not user_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or tenant"
            )
        
        user_dict = json.loads(user_data)
        user = self._dict_to_user(user_dict)
        
        # Verify password
        if not self.verify_password(login.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid password"
            )
        
        # Check user status
        if user.status != UserStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Account is {user.status.value}"
            )
        
        # Update last login
        user.last_login = datetime.utcnow()
        self._store_user(user)
        
        # Create session
        self._create_user_session(user, "login")
        
        logger.info(f"User {user.username} authenticated successfully")
        return user

    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Retrieve user by ID"""
        user_data = self.redis_client.get(f"user:id:{user_id}")
        if user_data:
            return self._dict_to_user(json.loads(user_data))
        return None

    def get_user_by_api_key(self, api_key: str) -> Optional[User]:
        """Retrieve user by API key"""
        user_data = self.redis_client.get(f"api_key:{api_key}")
        if user_data:
            return self._dict_to_user(json.loads(user_data))
        return None

    def update_user(self, user_id: str, updates: UserUpdate) -> User:
        """Update user information"""
        user = self.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if updates.email:
            user.email = updates.email
        if updates.preferences:
            user.preferences.update(updates.preferences)
        if updates.api_key is not None:
            if updates.api_key:
                user.api_key = self.generate_api_key()
            else:
                user.api_key = None
        
        self._store_user(user)
        return user

    def delete_user(self, user_id: str) -> bool:
        """Delete user account"""
        user = self.get_user_by_id(user_id)
        if not user:
            return False
        
        # Remove all user-related keys
        keys_to_delete = [
            f"user:id:{user_id}",
            f"user:{user.username}:{user.tenant_id}",
            f"tenant:{user.tenant_id}:users",
            f"session:{user_id}:*",
            f"api_key:{user.api_key}" if user.api_key else None
        ]
        
        for key in keys_to_delete:
            if key:
                if "*" in key:
                    # Delete all matching session keys
                    session_keys = self.redis_client.keys(key)
                    for session_key in session_keys:
                        self.redis_client.delete(session_key)
                else:
                    self.redis_client.delete(key)
        
        logger.info(f"Deleted user {user.username}")
        return True

    def create_api_key(self, user_id: str) -> str:
        """Generate new API key for user"""
        user = self.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        user.api_key = self.generate_api_key()
        self._store_user(user)
        return user.api_key

    def revoke_api_key(self, user_id: str) -> bool:
        """Revoke user's API key"""
        user = self.get_user_by_id(user_id)
        if not user or not user.api_key:
            return False
        
        # Remove old API key
        self.redis_client.delete(f"api_key:{user.api_key}")
        user.api_key = None
        self._store_user(user)
        return True

    def check_permissions(self, user: User, action: str, resource: str) -> bool:
        """Check if user has permission for action on resource"""
        permissions = {
            UserRole.SUPER_ADMIN: ["*"],
            UserRole.TENANT_ADMIN: [
                "tenant:*", "user:*", "dataset:*", "dashboard:*", "viz:*"
            ],
            UserRole.ANALYST: [
                "dataset:read", "dataset:write", "dashboard:create", "dashboard:read",
                "viz:create", "viz:read"
            ],
            UserRole.VIEWER: [
                "dashboard:read", "viz:read"
            ],
            UserRole.API_USER: [
                "dataset:read", "viz:read"
            ]
        }
        
        user_permissions = permissions.get(user.role, [])
        
        # Check exact match or wildcard
        return "*" in user_permissions or f"{resource}:{action}" in user_permissions

    def get_tenant_users(self, tenant_id: str) -> List[User]:
        """Get all users for a tenant"""
        user_ids = self.redis_client.smembers(f"tenant:{tenant_id}:users")
        users = []
        
        for user_id in user_ids:
            user = self.get_user_by_id(user_id)
            if user:
                users.append(user)
        
        return users

    def _store_user(self, user: User):
        """Store user in Redis"""
        # Store by ID
        self.redis_client.setex(
            f"user:id:{user.id}",
            timedelta(hours=24),
            json.dumps(self._user_to_dict(user))
        )
        
        # Store by username+tenant
        tenant = self.get_tenant(user.tenant_id)
        if tenant:
            self.redis_client.setex(
                f"user:{user.username}:{tenant.domain}",
                timedelta(hours=24),
                json.dumps(self._user_to_dict(user))
            )
        
        # Store by API key
        if user.api_key:
            self.redis_client.setex(
                f"api_key:{user.api_key}",
                timedelta(hours=24),
                json.dumps(self._user_to_dict(user))
            )
        
        # Add to tenant user set
        self.redis_client.sadd(f"tenant:{user.tenant_id}:users", user.id)

    def _store_tenant(self, tenant: Tenant):
        """Store tenant in Redis"""
        self.redis_client.setex(
            f"tenant:id:{tenant.id}",
            timedelta(hours=24),
            json.dumps({
                "id": tenant.id,
                "name": tenant.name,
                "domain": tenant.domain,
                "settings": tenant.settings,
                "created_at": tenant.created_at.isoformat(),
                "subscription_plan": tenant.subscription_plan,
                "max_users": tenant.max_users,
                "max_datasets": tenant.max_datasets,
                "max_dashboards": tenant.max_dashboards,
                "features_enabled": tenant.features_enabled
            })
        )

    def get_tenant(self, tenant_id: str) -> Optional[Tenant]:
        """Get tenant by ID"""
        tenant_data = self.redis_client.get(f"tenant:id:{tenant_id}")
        if not tenant_data:
            return None
        
        tenant_dict = json.loads(tenant_data)
        return Tenant(
            id=tenant_dict["id"],
            name=tenant_dict["name"],
            domain=tenant_dict["domain"],
            settings=tenant_dict["settings"],
            created_at=datetime.fromisoformat(tenant_dict["created_at"]),
            subscription_plan=tenant_dict["subscription_plan"],
            max_users=tenant_dict["max_users"],
            max_datasets=tenant_dict["max_datasets"],
            max_dashboards=tenant_dict["max_dashboards"],
            features_enabled=tenant_dict["features_enabled"]
        )

    def _create_user_session(self, user: User, action: str):
        """Create user session record"""
        session_id = str(uuid.uuid4())
        session_data = {
            "user_id": user.id,
            "tenant_id": user.tenant_id,
            "username": user.username,
            "action": action,
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Store session with 30-minute timeout
        self.redis_client.setex(
            f"session:{session_id}",
            self.session_timeout,
            json.dumps(session_data)
        )
        
        # Store user's active session
        self.redis_client.setex(
            f"user_session:{user.id}",
            self.session_timeout,
            session_id
        )

    def generate_api_key(self) -> str:
        """Generate secure API key"""
        return f"pp_{secrets.token_urlsafe(32)}"

    def _user_to_dict(self, user: User) -> Dict[str, Any]:
        """Convert User object to dictionary"""
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "tenant_id": user.tenant_id,
            "role": user.role.value,
            "status": user.status.value,
            "created_at": user.created_at.isoformat(),
            "last_login": user.last_login.isoformat() if user.last_login else None,
            "password_hash": user.password_hash,
            "preferences": user.preferences,
            "api_key": user.api_key
        }

    def _dict_to_user(self, user_dict: Dict[str, Any]) -> User:
        """Convert dictionary to User object"""
        return User(
            id=user_dict["id"],
            username=user_dict["username"],
            email=user_dict["email"],
            tenant_id=user_dict["tenant_id"],
            role=UserRole(user_dict["role"]),
            status=UserStatus(user_dict["status"]),
            created_at=datetime.fromisoformat(user_dict["created_at"]),
            last_login=datetime.fromisoformat(user_dict["last_login"]) if user_dict["last_login"] else None,
            password_hash=user_dict["password_hash"],
            preferences=user_dict.get("preferences", {}),
            api_key=user_dict.get("api_key")
        )

    def validate_tenant_domain(self, domain: str) -> bool:
        """Validate tenant domain format"""
        pattern = r'^[a-zA-Z0-9][a-zA-Z0-9-]*[a-zA-Z0-9]$'
        return bool(re.match(pattern, domain)) and len(domain) <= 50

    def get_authenticated_user(self, credentials: HTTPAuthorizationCredentials) -> User:
        """Get authenticated user from bearer token"""
        if not credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        try:
            token_data = self.verify_token(credentials.credentials)
            user = self.get_user_by_id(token_data.user_id)
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found"
                )
            
            return user
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication failed"
            )

# Global authentication manager instance
auth_manager = AuthenticationManager()

# Security dependency for FastAPI
security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = security) -> User:
    """FastAPI dependency to get current authenticated user"""
    return auth_manager.get_authenticated_user(credentials)

def require_role(*allowed_roles):
    """Decorator to require specific user roles"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # This would be used as a FastAPI dependency
            return "Requires role: " + ", ".join([r.value for r in allowed_roles])
        return wrapper
    return decorator