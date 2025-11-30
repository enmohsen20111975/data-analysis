"""
PowerPy Phase 4 - Enterprise Security & Compliance System
Advanced security features including SSO, audit logging, encryption, and compliance
"""

import hashlib
import hmac
import base64
import secrets
import jwt
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import logging
import json
import sqlite3
import threading
from pathlib import Path

# Cryptography
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization

# SSO and OAuth
import httpx
from jose import JWTError, jwt as jose_jwt
from passlib.context import CryptContext

# Audit logging
import structlog

# Configure logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

class SecurityLevel(Enum):
    """Security levels for data classification"""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    TOP_SECRET = "top_secret"

class AuditEventType(Enum):
    """Types of audit events"""
    LOGIN = "login"
    LOGOUT = "logout"
    LOGIN_FAILED = "login_failed"
    PASSWORD_CHANGED = "password_changed"
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    PERMISSION_GRANTED = "permission_granted"
    PERMISSION_REVOKED = "permission_revoked"
    DATA_ACCESSED = "data_accessed"
    DATA_MODIFIED = "data_modified"
    DATA_EXPORTED = "data_exported"
    DATA_DELETED = "data_deleted"
    SYSTEM_ACCESS = "system_access"
    CONFIGURATION_CHANGED = "configuration_changed"
    SECURITY_VIOLATION = "security_violation"
    SSO_AUTHENTICATION = "sso_authentication"
    API_ACCESS = "api_access"

class ComplianceFramework(Enum):
    """Supported compliance frameworks"""
    GDPR = "gdpr"
    SOX = "sox"
    HIPAA = "hipaa"
    PCI_DSS = "pci_dss"
    SOC2 = "soc2"
    ISO27001 = "iso27001"

@dataclass
class SecurityPolicy:
    """Security policy configuration"""
    policy_id: str
    name: str
    description: str
    min_password_length: int = 12
    require_uppercase: bool = True
    require_lowercase: bool = True
    require_numbers: bool = True
    require_special_chars: bool = True
    password_expiry_days: int = 90
    max_failed_attempts: int = 5
    lockout_duration_minutes: int = 30
    session_timeout_minutes: int = 480
    require_mfa: bool = False
    allowed_ip_ranges: List[str] = field(default_factory=list)
    data_classification_required: bool = True
    audit_retention_days: int = 2555  # 7 years

@dataclass
class AuditEvent:
    """Audit log event"""
    event_id: str
    event_type: AuditEventType
    user_id: str
    user_session: str
    resource_id: Optional[str] = None
    resource_type: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    details: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    risk_score: float = 0.0
    compliance_tags: List[str] = field(default_factory=list)

@dataclass
class DataClassification:
    """Data classification information"""
    resource_id: str
    resource_type: str
    security_level: SecurityLevel
    owner_id: str
    retention_period_days: int
    encryption_required: bool = True
    access_restrictions: List[str] = field(default_factory=list)
    compliance_frameworks: List[ComplianceFramework] = field(default_factory=list)

@dataclass
class SSOProvider:
    """SSO provider configuration"""
    provider_id: str
    name: str
    provider_type: str  # saml, oauth, oidc
    client_id: str
    client_secret: Optional[str] = None
    authorization_url: str
    token_url: str
    userinfo_url: str
    scopes: List[str] = field(default_factory=list)
    attributes_mapping: Dict[str, str] = field(default_factory=dict)
    enabled: bool = True

class EncryptionService:
    """Data encryption and decryption service"""
    
    def __init__(self, master_key: Optional[bytes] = None):
        if master_key is None:
            master_key = Fernet.generate_key()
        
        self.fernet = Fernet(master_key)
        self.key_rotation_interval = timedelta(days=90)
        self.last_key_rotation = datetime.now()
    
    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data"""
        try:
            encrypted_bytes = self.fernet.encrypt(data.encode())
            return base64.b64encode(encrypted_bytes).decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        try:
            encrypted_bytes = base64.b64decode(encrypted_data.encode())
            decrypted_bytes = self.fernet.decrypt(encrypted_bytes)
            return decrypted_bytes.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def encrypt_file(self, file_path: str, output_path: Optional[str] = None) -> str:
        """Encrypt a file"""
        try:
            if output_path is None:
                output_path = f"{file_path}.encrypted"
            
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            encrypted_data = self.fernet.encrypt(file_data)
            
            with open(output_path, 'wb') as f:
                f.write(encrypted_data)
            
            logger.info(f"File encrypted: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"File encryption failed: {e}")
            raise
    
    def decrypt_file(self, encrypted_file_path: str, output_path: Optional[str] = None) -> str:
        """Decrypt a file"""
        try:
            if output_path is None:
                output_path = encrypted_file_path.replace('.encrypted', '')
            
            with open(encrypted_file_path, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted_data = self.fernet.decrypt(encrypted_data)
            
            with open(output_path, 'wb') as f:
                f.write(decrypted_data)
            
            logger.info(f"File decrypted: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"File decryption failed: {e}")
            raise
    
    def rotate_master_key(self) -> bytes:
        """Rotate encryption master key"""
        new_key = Fernet.generate_key()
        old_fernet = self.fernet
        self.fernet = Fernet(new_key)
        self.last_key_rotation = datetime.now()
        
        logger.info("Encryption key rotated")
        return new_key
    
    def generate_encrypted_backup(self, data: Dict[str, Any], backup_id: str) -> str:
        """Generate encrypted backup of data"""
        try:
            backup_data = json.dumps(data, default=str)
            encrypted_backup = self.encrypt_data(backup_data)
            
            backup_file = f"backup_{backup_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.enc"
            
            with open(backup_file, 'w') as f:
                f.write(encrypted_backup)
            
            logger.info(f"Encrypted backup created: {backup_file}")
            return backup_file
            
        except Exception as e:
            logger.error(f"Backup creation failed: {e}")
            raise

class AuditService:
    """Comprehensive audit logging and compliance"""
    
    def __init__(self, db_path: str = "security_audit.db"):
        self.db_path = db_path
        self.lock = threading.Lock()
        self._init_database()
    
    def _init_database(self):
        """Initialize audit database"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Audit events table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS audit_events (
                        event_id TEXT PRIMARY KEY,
                        event_type TEXT NOT NULL,
                        user_id TEXT NOT NULL,
                        user_session TEXT,
                        resource_id TEXT,
                        resource_type TEXT,
                        ip_address TEXT,
                        user_agent TEXT,
                        details TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        risk_score REAL DEFAULT 0.0,
                        compliance_tags TEXT,
                        processed BOOLEAN DEFAULT FALSE
                    )
                ''')
                
                # Data classification table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS data_classifications (
                        resource_id TEXT PRIMARY KEY,
                        resource_type TEXT NOT NULL,
                        security_level TEXT NOT NULL,
                        owner_id TEXT NOT NULL,
                        retention_period_days INTEGER,
                        encryption_required BOOLEAN DEFAULT TRUE,
                        access_restrictions TEXT,
                        compliance_frameworks TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Security policies table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS security_policies (
                        policy_id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        description TEXT,
                        config TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Compliance reports table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS compliance_reports (
                        report_id TEXT PRIMARY KEY,
                        framework TEXT NOT NULL,
                        period_start TIMESTAMP NOT NULL,
                        period_end TIMESTAMP NOT NULL,
                        status TEXT NOT NULL,
                        findings TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Data access logs table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS data_access_logs (
                        access_id TEXT PRIMARY KEY,
                        user_id TEXT NOT NULL,
                        resource_id TEXT NOT NULL,
                        access_type TEXT NOT NULL,
                        ip_address TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        authorized BOOLEAN DEFAULT TRUE,
                        compliance_check BOOLEAN DEFAULT TRUE
                    )
                ''')
                
                conn.commit()
                conn.close()
                logger.info("Audit database initialized")
                
        except Exception as e:
            logger.error(f"Failed to initialize audit database: {e}")
            raise
    
    def log_event(self, event: AuditEvent):
        """Log an audit event"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO audit_events
                    (event_id, event_type, user_id, user_session, resource_id, 
                     resource_type, ip_address, user_agent, details, 
                     risk_score, compliance_tags)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    event.event_id, event.event_type.value, event.user_id, 
                    event.user_session, event.resource_id, event.resource_type,
                    event.ip_address, event.user_agent, json.dumps(event.details),
                    event.risk_score, json.dumps(event.compliance_tags)
                ))
                
                conn.commit()
                conn.close()
                
                logger.info(f"Audit event logged: {event.event_type.value}")
                
        except Exception as e:
            logger.error(f"Failed to log audit event: {e}")
    
    def classify_data(self, classification: DataClassification):
        """Store data classification"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT OR REPLACE INTO data_classifications
                    (resource_id, resource_type, security_level, owner_id,
                     retention_period_days, encryption_required, access_restrictions,
                     compliance_frameworks, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (
                    classification.resource_id, classification.resource_type,
                    classification.security_level.value, classification.owner_id,
                    classification.retention_period_days, classification.encryption_required,
                    json.dumps(classification.access_restrictions),
                    json.dumps([cf.value for cf in classification.compliance_frameworks])
                ))
                
                conn.commit()
                conn.close()
                
                logger.info(f"Data classified: {classification.resource_id} as {classification.security_level.value}")
                
        except Exception as e:
            logger.error(f"Failed to classify data: {e}")
    
    def get_data_classification(self, resource_id: str) -> Optional[DataClassification]:
        """Get data classification for a resource"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM data_classifications WHERE resource_id = ?
                ''', (resource_id,))
                
                row = cursor.fetchone()
                conn.close()
                
                if row:
                    return DataClassification(
                        resource_id=row[0],
                        resource_type=row[1],
                        security_level=SecurityLevel(row[2]),
                        owner_id=row[3],
                        retention_period_days=row[4],
                        encryption_required=bool(row[5]),
                        access_restrictions=json.loads(row[6] or "[]"),
                        compliance_frameworks=[ComplianceFramework(cf) for cf in json.loads(row[7] or "[]")]
                    )
                
                return None
                
        except Exception as e:
            logger.error(f"Failed to get data classification: {e}")
            return None
    
    def save_security_policy(self, policy: SecurityPolicy):
        """Save security policy configuration"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                config = {
                    'min_password_length': policy.min_password_length,
                    'require_uppercase': policy.require_uppercase,
                    'require_lowercase': policy.require_lowercase,
                    'require_numbers': policy.require_numbers,
                    'require_special_chars': policy.require_special_chars,
                    'password_expiry_days': policy.password_expiry_days,
                    'max_failed_attempts': policy.max_failed_attempts,
                    'lockout_duration_minutes': policy.lockout_duration_minutes,
                    'session_timeout_minutes': policy.session_timeout_minutes,
                    'require_mfa': policy.require_mfa,
                    'allowed_ip_ranges': policy.allowed_ip_ranges,
                    'data_classification_required': policy.data_classification_required,
                    'audit_retention_days': policy.audit_retention_days
                }
                
                cursor.execute('''
                    INSERT OR REPLACE INTO security_policies
                    (policy_id, name, description, config, updated_at)
                    VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (policy.policy_id, policy.name, policy.description, json.dumps(config)))
                
                conn.commit()
                conn.close()
                
                logger.info(f"Security policy saved: {policy.policy_id}")
                
        except Exception as e:
            logger.error(f"Failed to save security policy: {e}")
    
    def get_audit_events(self, filters: Dict[str, Any], limit: int = 1000) -> List[AuditEvent]:
        """Get audit events with filters"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                query = "SELECT * FROM audit_events WHERE 1=1"
                params = []
                
                if 'user_id' in filters:
                    query += " AND user_id = ?"
                    params.append(filters['user_id'])
                
                if 'event_type' in filters:
                    query += " AND event_type = ?"
                    params.append(filters['event_type'])
                
                if 'start_date' in filters:
                    query += " AND timestamp >= ?"
                    params.append(filters['start_date'])
                
                if 'end_date' in filters:
                    query += " AND timestamp <= ?"
                    params.append(filters['end_date'])
                
                if 'risk_score_min' in filters:
                    query += " AND risk_score >= ?"
                    params.append(filters['risk_score_min'])
                
                query += " ORDER BY timestamp DESC LIMIT ?"
                params.append(limit)
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                conn.close()
                
                events = []
                for row in rows:
                    event = AuditEvent(
                        event_id=row[0],
                        event_type=AuditEventType(row[1]),
                        user_id=row[2],
                        user_session=row[3],
                        resource_id=row[4],
                        resource_type=row[5],
                        ip_address=row[6],
                        user_agent=row[7],
                        details=json.loads(row[8] or "{}"),
                        timestamp=row[9],
                        risk_score=row[10],
                        compliance_tags=json.loads(row[11] or "[]")
                    )
                    events.append(event)
                
                return events
                
        except Exception as e:
            logger.error(f"Failed to get audit events: {e}")
            return []
    
    def generate_compliance_report(self, framework: ComplianceFramework, 
                                 start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Generate compliance report for specific framework"""
        try:
            events = self.get_audit_events({
                'start_date': start_date,
                'end_date': end_date
            }, limit=10000)
            
            report = {
                'framework': framework.value,
                'period': {
                    'start': start_date.isoformat(),
                    'end': end_date.isoformat()
                },
                'summary': {
                    'total_events': len(events),
                    'high_risk_events': len([e for e in events if e.risk_score > 0.7]),
                    'compliance_violations': 0,
                    'security_incidents': len([e for e in events if e.event_type == AuditEventType.SECURITY_VIOLATION])
                },
                'findings': [],
                'recommendations': []
            }
            
            # Framework-specific analysis
            if framework == ComplianceFramework.GDPR:
                # Check for personal data access
                personal_data_access = [e for e in events if 'personal_data' in str(e.details).lower()]
                report['summary']['personal_data_access'] = len(personal_data_access)
                
                if len(personal_data_access) > 0:
                    report['findings'].append({
                        'severity': 'medium',
                        'description': f"Personal data accessed {len(personal_data_access)} times",
                        'recommendation': "Ensure proper consent and data minimization practices"
                    })
            
            elif framework == ComplianceFramework.SOX:
                # Check for financial data modifications
                financial_modifications = [e for e in events if e.event_type == AuditEventType.DATA_MODIFIED 
                                        and 'financial' in str(e.details).lower()]
                report['summary']['financial_data_modifications'] = len(financial_modifications)
                
                if len(financial_modifications) > 0:
                    report['findings'].append({
                        'severity': 'high',
                        'description': f"Financial data modified {len(financial_modifications)} times",
                        'recommendation': "Review all financial data modifications for proper authorization"
                    })
            
            elif framework == ComplianceFramework.HIPAA:
                # Check for PHI access
                phi_access = [e for e in events if 'phi' in str(e.details).lower() or 'health' in str(e.details).lower()]
                report['summary']['phi_access'] = len(phi_access)
                
                if len(phi_access) > 0:
                    report['findings'].append({
                        'severity': 'critical',
                        'description': f"Protected Health Information accessed {len(phi_access)} times",
                        'recommendation': "Ensure all PHI access is properly logged and authorized"
                    })
            
            # Generate recommendations based on findings
            high_risk_count = report['summary']['high_risk_events']
            if high_risk_count > 0:
                report['recommendations'].append("Review and strengthen access controls for high-risk events")
            
            total_events = report['summary']['total_events']
            if total_events < 100:  # Low activity might indicate incomplete logging
                report['recommendations'].append("Verify that all security events are being properly logged")
            
            logger.info(f"Generated {framework.value} compliance report")
            return report
            
        except Exception as e:
            logger.error(f"Failed to generate compliance report: {e}")
            raise

class SSOAuthService:
    """Single Sign-On authentication service"""
    
    def __init__(self):
        self.providers: Dict[str, SSOProvider] = {}
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.jwt_secret = secrets.token_urlsafe(32)
        self.jwt_algorithm = "HS256"
    
    def add_sso_provider(self, provider: SSOProvider):
        """Add SSO provider configuration"""
        self.providers[provider.provider_id] = provider
        logger.info(f"SSO provider added: {provider.name}")
    
    def get_authorization_url(self, provider_id: str, redirect_uri: str, state: str) -> str:
        """Get authorization URL for SSO provider"""
        try:
            provider = self.providers.get(provider_id)
            if not provider:
                raise ValueError(f"Provider {provider_id} not found")
            
            if provider.provider_type in ['oauth', 'oidc']:
                params = {
                    'client_id': provider.client_id,
                    'redirect_uri': redirect_uri,
                    'response_type': 'code',
                    'scope': ' '.join(provider.scopes),
                    'state': state
                }
                
                from urllib.parse import urlencode
                return f"{provider.authorization_url}?{urlencode(params)}"
            
            else:
                raise ValueError(f"Unsupported provider type: {provider.provider_type}")
                
        except Exception as e:
            logger.error(f"Failed to get authorization URL: {e}")
            raise
    
    async def exchange_code_for_token(self, provider_id: str, code: str, 
                                    redirect_uri: str) -> Dict[str, Any]:
        """Exchange authorization code for access token"""
        try:
            provider = self.providers.get(provider_id)
            if not provider:
                raise ValueError(f"Provider {provider_id} not found")
            
            async with httpx.AsyncClient() as client:
                token_data = {
                    'grant_type': 'authorization_code',
                    'code': code,
                    'redirect_uri': redirect_uri,
                    'client_id': provider.client_id,
                    'client_secret': provider.client_secret
                }
                
                response = await client.post(provider.token_url, data=token_data)
                response.raise_for_status()
                
                return response.json()
                
        except Exception as e:
            logger.error(f"Token exchange failed: {e}")
            raise
    
    async def get_user_info(self, provider_id: str, access_token: str) -> Dict[str, Any]:
        """Get user information from SSO provider"""
        try:
            provider = self.providers.get(provider_id)
            if not provider:
                raise ValueError(f"Provider {provider_id} not found")
            
            headers = {'Authorization': f'Bearer {access_token}'}
            
            async with httpx.AsyncClient() as client:
                response = await client.get(provider.userinfo_url, headers=headers)
                response.raise_for_status()
                
                user_info = response.json()
                
                # Map provider attributes to our user fields
                mapped_user = {}
                for our_field, provider_field in provider.attributes_mapping.items():
                    mapped_user[our_field] = user_info.get(provider_field)
                
                return mapped_user
                
        except Exception as e:
            logger.error(f"Failed to get user info: {e}")
            raise
    
    def create_jwt_token(self, user_id: str, additional_claims: Dict[str, Any] = None) -> str:
        """Create JWT token for user session"""
        try:
            claims = {
                'sub': user_id,
                'iat': datetime.utcnow(),
                'exp': datetime.utcnow() + timedelta(hours=8),
                'iss': 'powerpy',
                'aud': 'powerpy'
            }
            
            if additional_claims:
                claims.update(additional_claims)
            
            token = jose_jwt.encode(claims, self.jwt_secret, algorithm=self.jwt_algorithm)
            return token
            
        except Exception as e:
            logger.error(f"JWT token creation failed: {e}")
            raise
    
    def verify_jwt_token(self, token: str) -> Dict[str, Any]:
        """Verify and decode JWT token"""
        try:
            payload = jose_jwt.decode(token, self.jwt_secret, algorithms=[self.jwt_algorithm])
            return payload
        except JWTError as e:
            logger.error(f"JWT token verification failed: {e}")
            raise

class SecurityManager:
    """Main security management service"""
    
    def __init__(self, audit_db_path: str = "security_audit.db"):
        self.audit_service = AuditService(audit_db_path)
        self.encryption_service = EncryptionService()
        self.sso_service = SSOAuthService()
        self.security_policies: Dict[str, SecurityPolicy] = {}
        
        # Load default security policy
        self._load_default_security_policy()
    
    def _load_default_security_policy(self):
        """Load default enterprise security policy"""
        default_policy = SecurityPolicy(
            policy_id="default_enterprise",
            name="Default Enterprise Security Policy",
            description="Standard enterprise security policy for PowerPy",
            min_password_length=14,
            require_uppercase=True,
            require_lowercase=True,
            require_numbers=True,
            require_special_chars=True,
            password_expiry_days=90,
            max_failed_attempts=5,
            lockout_duration_minutes=30,
            session_timeout_minutes=480,
            require_mfa=True,
            audit_retention_days=2555
        )
        
        self.security_policies["default_enterprise"] = default_policy
        self.audit_service.save_security_policy(default_policy)
    
    def create_sso_provider(self, provider_config: Dict[str, Any]) -> SSOProvider:
        """Create and configure SSO provider"""
        try:
            provider = SSOProvider(
                provider_id=provider_config['provider_id'],
                name=provider_config['name'],
                provider_type=provider_config['provider_type'],
                client_id=provider_config['client_id'],
                client_secret=provider_config.get('client_secret'),
                authorization_url=provider_config['authorization_url'],
                token_url=provider_config['token_url'],
                userinfo_url=provider_config['userinfo_url'],
                scopes=provider_config.get('scopes', []),
                attributes_mapping=provider_config.get('attributes_mapping', {})
            )
            
            self.sso_service.add_sso_provider(provider)
            
            # Log security configuration change
            audit_event = AuditEvent(
                event_id=f"sso_config_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                event_type=AuditEventType.CONFIGURATION_CHANGED,
                user_id="system",
                user_session="system",
                details={
                    'action': 'sso_provider_added',
                    'provider_id': provider.provider_id,
                    'provider_name': provider.name
                }
            )
            self.audit_service.log_event(audit_event)
            
            return provider
            
        except Exception as e:
            logger.error(f"Failed to create SSO provider: {e}")
            raise
    
    def classify_resource(self, resource_id: str, resource_type: str, 
                         security_level: SecurityLevel, owner_id: str,
                         compliance_frameworks: List[ComplianceFramework] = None) -> DataClassification:
        """Classify a data resource"""
        try:
            classification = DataClassification(
                resource_id=resource_id,
                resource_type=resource_type,
                security_level=security_level,
                owner_id=owner_id,
                retention_period_days=2555 if security_level in [SecurityLevel.CONFIDENTIAL, SecurityLevel.RESTRICTED] else 1095,
                compliance_frameworks=compliance_frameworks or []
            )
            
            self.audit_service.classify_data(classification)
            
            # Log data classification
            audit_event = AuditEvent(
                event_id=f"classify_{resource_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                event_type=AuditEventType.DATA_ACCESSED,
                user_id=owner_id,
                user_session="system",
                resource_id=resource_id,
                resource_type=resource_type,
                details={
                    'action': 'data_classified',
                    'security_level': security_level.value,
                    'compliance_frameworks': [cf.value for cf in classification.compliance_frameworks]
                }
            )
            self.audit_service.log_event(audit_event)
            
            return classification
            
        except Exception as e:
            logger.error(f"Failed to classify resource: {e}")
            raise
    
    def encrypt_sensitive_data(self, data: str, resource_id: str) -> str:
        """Encrypt sensitive data based on classification"""
        try:
            classification = self.audit_service.get_data_classification(resource_id)
            
            if classification and classification.encryption_required:
                return self.encryption_service.encrypt_data(data)
            else:
                return data
                
        except Exception as e:
            logger.error(f"Failed to encrypt data: {e}")
            raise
    
    def decrypt_sensitive_data(self, encrypted_data: str, resource_id: str) -> str:
        """Decrypt sensitive data"""
        try:
            classification = self.audit_service.get_data_classification(resource_id)
            
            if classification and classification.encryption_required:
                return self.encryption_service.decrypt_data(encrypted_data)
            else:
                return encrypted_data
                
        except Exception as e:
            logger.error(f"Failed to decrypt data: {e}")
            raise
    
    def check_access_authorization(self, user_id: str, resource_id: str, 
                                 action: str) -> bool:
        """Check if user is authorized to perform action on resource"""
        try:
            classification = self.audit_service.get_data_classification(resource_id)
            
            if not classification:
                return True  # No classification, allow access
            
            # Check access restrictions
            if classification.access_restrictions and user_id not in classification.access_restrictions:
                # Log unauthorized access attempt
                audit_event = AuditEvent(
                    event_id=f"unauthorized_{resource_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    event_type=AuditEventType.SECURITY_VIOLATION,
                    user_id=user_id,
                    user_session="unknown",
                    resource_id=resource_id,
                    resource_type=classification.resource_type,
                    details={
                        'action': action,
                        'reason': 'user_not_in_access_restrictions',
                        'security_level': classification.security_level.value
                    },
                    risk_score=0.8
                )
                self.audit_service.log_event(audit_event)
                return False
            
            # Log authorized access
            audit_event = AuditEvent(
                event_id=f"access_{resource_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                event_type=AuditEventType.DATA_ACCESSED,
                user_id=user_id,
                user_session="session",
                resource_id=resource_id,
                resource_type=classification.resource_type,
                details={
                    'action': action,
                    'security_level': classification.security_level.value
                },
                compliance_tags=[cf.value for cf in classification.compliance_frameworks]
            )
            self.audit_service.log_event(audit_event)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to check access authorization: {e}")
            return False
    
    def generate_security_report(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Generate comprehensive security report"""
        try:
            # Get audit events
            events = self.audit_service.get_audit_events({
                'start_date': start_date,
                'end_date': end_date
            }, limit=10000)
            
            # Analyze security metrics
            total_events = len(events)
            login_attempts = len([e for e in events if e.event_type == AuditEventType.LOGIN])
            failed_logins = len([e for e in events if e.event_type == AuditEventType.LOGIN_FAILED])
            security_violations = len([e for e in events if e.event_type == AuditEventType.SECURITY_VIOLATION])
            high_risk_events = len([e for e in events if e.risk_score > 0.7])
            
            report = {
                'report_period': {
                    'start': start_date.isoformat(),
                    'end': end_date.isoformat()
                },
                'summary': {
                    'total_events': total_events,
                    'login_attempts': login_attempts,
                    'failed_logins': failed_logins,
                    'success_rate': (login_attempts - failed_logins) / login_attempts if login_attempts > 0 else 0,
                    'security_violations': security_violations,
                    'high_risk_events': high_risk_events
                },
                'threat_analysis': {
                    'failed_login_rate': failed_logins / login_attempts if login_attempts > 0 else 0,
                    'violation_rate': security_violations / total_events if total_events > 0 else 0,
                    'average_risk_score': sum(e.risk_score for e in events) / total_events if total_events > 0 else 0
                },
                'compliance_status': {
                    'gdpr_events': len([e for e in events if 'gdpr' in e.compliance_tags]),
                    'sox_events': len([e for e in events if 'sox' in e.compliance_tags]),
                    'hipaa_events': len([e for e in events if 'hipaa' in e.compliance_tags])
                },
                'recommendations': []
            }
            
            # Generate recommendations
            if failed_logins / login_attempts > 0.1 if login_attempts > 0 else False:
                report['recommendations'].append("High failed login rate detected - consider implementing account lockout")
            
            if security_violations > 0:
                report['recommendations'].append("Security violations detected - review access controls and user permissions")
            
            if high_risk_events > 5:
                report['recommendations'].append("Multiple high-risk events detected - implement additional monitoring")
            
            logger.info("Security report generated successfully")
            return report
            
        except Exception as e:
            logger.error(f"Failed to generate security report: {e}")
            raise

# Export main classes
__all__ = [
    'SecurityManager',
    'AuditService',
    'SSOAuthService',
    'EncryptionService',
    'SecurityPolicy',
    'AuditEvent',
    'DataClassification',
    'SSOProvider',
    'SecurityLevel',
    'AuditEventType',
    'ComplianceFramework'
]