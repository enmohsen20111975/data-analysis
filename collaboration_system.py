"""
PowerPy Phase 4 - Real-time Collaboration System
WebSocket-based real-time sharing, commenting, and collaborative editing
"""

import asyncio
import json
import uuid
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import logging
from pathlib import Path

# WebSocket support
import websockets
from websockets.server import serve
from websockets.exceptions import ConnectionClosed

# User management (would integrate with auth_system.py in real implementation)
import jwt
import bcrypt
from jose import JWTError

# Database simulation (in production, use proper database)
import sqlite3
import threading

# Notification system
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CollaborationEventType(Enum):
    """Types of collaboration events"""
    USER_JOINED = "user_joined"
    USER_LEFT = "user_left"
    USER_TYPING = "user_typing"
    COMMENT_ADDED = "comment_added"
    COMMENT_EDITED = "comment_edited"
    COMMENT_DELETED = "comment_deleted"
    DASHBOARD_SHARED = "dashboard_shared"
    DASHBOARD_UNSHARED = "dashboard_unshared"
    PERMISSION_CHANGED = "permission_changed"
    CURSOR_MOVED = "cursor_moved"
    DASHBOARD_UPDATED = "dashboard_updated"
    NOTIFICATION_SENT = "notification_sent"

class PermissionLevel(Enum):
    """Permission levels for sharing"""
    VIEWER = "viewer"
    COMMENTER = "commenter"
    EDITOR = "editor"
    OWNER = "owner"

@dataclass
class User:
    """User information"""
    user_id: str
    username: str
    email: str
    display_name: str
    avatar_url: Optional[str] = None
    is_online: bool = False
    last_seen: Optional[datetime] = None
    permissions: Dict[str, PermissionLevel] = field(default_factory=dict)

@dataclass
class CollaborationSession:
    """Active collaboration session"""
    session_id: str
    dashboard_id: str
    users: Dict[str, User] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)
    comments: List[Dict[str, Any]] = field(default_factory=list)
    cursors: Dict[str, Dict[str, float]] = field(default_factory=dict)  # user_id -> {x, y}

@dataclass
class Comment:
    """Comment in a dashboard"""
    comment_id: str
    dashboard_id: str
    user_id: str
    content: str
    position: Optional[Dict[str, float]] = None  # x, y coordinates
    parent_comment_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    resolved: bool = False
    reactions: Dict[str, List[str]] = field(default_factory=dict)  # reaction -> list of user_ids

@dataclass
class ShareLink:
    """Dashboard sharing link"""
    share_id: str
    dashboard_id: str
    created_by: str
    permissions: PermissionLevel
    expires_at: Optional[datetime] = None
    password_protected: bool = False
    password_hash: Optional[str] = None
    access_count: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    last_accessed: Optional[datetime] = None

@dataclass
class CollaborationEvent:
    """Event in collaboration session"""
    event_id: str
    event_type: CollaborationEventType
    session_id: str
    user_id: str
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)

class CollaborationDatabase:
    """Database management for collaboration features"""
    
    def __init__(self, db_path: str = "collaboration.db"):
        self.db_path = db_path
        self.lock = threading.Lock()
        self._init_database()
    
    def _init_database(self):
        """Initialize collaboration database"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Users table (extended from auth system)
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        user_id TEXT PRIMARY KEY,
                        username TEXT UNIQUE NOT NULL,
                        email TEXT UNIQUE NOT NULL,
                        display_name TEXT,
                        avatar_url TEXT,
                        is_online BOOLEAN DEFAULT FALSE,
                        last_seen TIMESTAMP,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Sessions table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS sessions (
                        session_id TEXT PRIMARY KEY,
                        dashboard_id TEXT NOT NULL,
                        user_id TEXT NOT NULL,
                        joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (user_id)
                    )
                ''')
                
                # Comments table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS comments (
                        comment_id TEXT PRIMARY KEY,
                        dashboard_id TEXT NOT NULL,
                        user_id TEXT NOT NULL,
                        content TEXT NOT NULL,
                        position_x REAL,
                        position_y REAL,
                        parent_comment_id TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP,
                        resolved BOOLEAN DEFAULT FALSE,
                        FOREIGN KEY (user_id) REFERENCES users (user_id)
                    )
                ''')
                
                # Reactions table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS comment_reactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        comment_id TEXT NOT NULL,
                        user_id TEXT NOT NULL,
                        reaction TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (comment_id) REFERENCES comments (comment_id),
                        FOREIGN KEY (user_id) REFERENCES users (user_id)
                    )
                ''')
                
                # Share links table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS share_links (
                        share_id TEXT PRIMARY KEY,
                        dashboard_id TEXT NOT NULL,
                        created_by TEXT NOT NULL,
                        permissions TEXT NOT NULL,
                        expires_at TIMESTAMP,
                        password_protected BOOLEAN DEFAULT FALSE,
                        password_hash TEXT,
                        access_count INTEGER DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_accessed TIMESTAMP,
                        FOREIGN KEY (created_by) REFERENCES users (user_id)
                    )
                ''')
                
                # Events table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS collaboration_events (
                        event_id TEXT PRIMARY KEY,
                        event_type TEXT NOT NULL,
                        session_id TEXT NOT NULL,
                        user_id TEXT NOT NULL,
                        data TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                conn.close()
                logger.info("Collaboration database initialized")
                
        except Exception as e:
            logger.error(f"Failed to initialize collaboration database: {e}")
            raise
    
    def save_user(self, user: User):
        """Save or update user information"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO users 
                (user_id, username, email, display_name, avatar_url, is_online, last_seen)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user.user_id, user.username, user.email, user.display_name, 
                  user.avatar_url, user.is_online, user.last_seen))
            
            conn.commit()
            conn.close()
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get user information"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return User(
                    user_id=row[0],
                    username=row[1],
                    email=row[2],
                    display_name=row[3],
                    avatar_url=row[4],
                    is_online=bool(row[5]),
                    last_seen=row[6]
                )
            return None
    
    def save_comment(self, comment: Comment):
        """Save comment to database"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO comments
                (comment_id, dashboard_id, user_id, content, position_x, position_y, 
                 parent_comment_id, created_at, updated_at, resolved)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (comment.comment_id, comment.dashboard_id, comment.user_id, comment.content,
                  comment.position.get('x') if comment.position else None,
                  comment.position.get('y') if comment.position else None,
                  comment.parent_comment_id, comment.created_at, comment.updated_at, comment.resolved))
            
            conn.commit()
            conn.close()
    
    def get_comments(self, dashboard_id: str) -> List[Comment]:
        """Get all comments for a dashboard"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM comments 
                WHERE dashboard_id = ? 
                ORDER BY created_at ASC
            ''', (dashboard_id,))
            
            rows = cursor.fetchall()
            conn.close()
            
            comments = []
            for row in rows:
                comment = Comment(
                    comment_id=row[0],
                    dashboard_id=row[1],
                    user_id=row[2],
                    content=row[3],
                    position={'x': row[4], 'y': row[5]} if row[4] and row[5] else None,
                    parent_comment_id=row[6],
                    created_at=row[7],
                    updated_at=row[8],
                    resolved=bool(row[9])
                )
                comments.append(comment)
            
            return comments
    
    def save_share_link(self, share_link: ShareLink):
        """Save share link to database"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO share_links
                (share_id, dashboard_id, created_by, permissions, expires_at, 
                 password_protected, password_hash, access_count, created_at, last_accessed)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (share_link.share_id, share_link.dashboard_id, share_link.created_by,
                  share_link.permissions.value, share_link.expires_at, share_link.password_protected,
                  share_link.password_hash, share_link.access_count, share_link.created_at, share_link.last_accessed))
            
            conn.commit()
            conn.close()
    
    def get_share_link(self, share_id: str) -> Optional[ShareLink]:
        """Get share link information"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM share_links WHERE share_id = ?', (share_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return ShareLink(
                    share_id=row[0],
                    dashboard_id=row[1],
                    created_by=row[2],
                    permissions=PermissionLevel(row[3]),
                    expires_at=row[4],
                    password_protected=bool(row[5]),
                    password_hash=row[6],
                    access_count=row[7],
                    created_at=row[8],
                    last_accessed=row[9]
                )
            return None
    
    def save_event(self, event: CollaborationEvent):
        """Save collaboration event"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO collaboration_events
                (event_id, event_type, session_id, user_id, data, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (event.event_id, event.event_type.value, event.session_id, event.user_id,
                  json.dumps(event.data), event.timestamp))
            
            conn.commit()
            conn.close()

class NotificationService:
    """Send notifications to users"""
    
    def __init__(self, smtp_config: Dict[str, Any] = None):
        self.smtp_config = smtp_config or {}
    
    async def send_email_notification(self, to_email: str, subject: str, body: str):
        """Send email notification"""
        try:
            if not all(key in self.smtp_config for key in ['smtp_server', 'smtp_port', 'username', 'password']):
                logger.warning("SMTP configuration incomplete, skipping email")
                return
            
            msg = MIMEText(body)
            msg['Subject'] = subject
            msg['From'] = self.smtp_config['username']
            msg['To'] = to_email
            
            with smtplib.SMTP(self.smtp_config['smtp_server'], self.smtp_config['smtp_port']) as server:
                server.starttls()
                server.login(self.smtp_config['username'], self.smtp_config['password'])
                server.send_message(msg)
            
            logger.info(f"Email sent to {to_email}")
            
        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")
    
    async def send_comment_notification(self, comment: Comment, dashboard_name: str, 
                                      recipient_user: User, commenter_user: User):
        """Send notification about new comment"""
        try:
            subject = f"New comment on {dashboard_name}"
            body = f"""
            {commenter_user.display_name} added a comment to {dashboard_name}:
            
            "{comment.content}"
            
            View the dashboard: [Dashboard Link]
            
            PowerPy Collaboration System
            """
            
            if recipient_user.email:
                await self.send_email_notification(recipient_user.email, subject, body)
            
        except Exception as e:
            logger.error(f"Failed to send comment notification: {e}")

class WebSocketCollaborationServer:
    """WebSocket server for real-time collaboration"""
    
    def __init__(self, host: str = "localhost", port: int = 8765):
        self.host = host
        self.port = port
        self.db = CollaborationDatabase()
        self.notification_service = NotificationService()
        self.active_sessions: Dict[str, CollaborationSession] = {}
        self.connected_clients: Dict[str, websockets.WebSocketServerProtocol] = {}
        self.user_sessions: Dict[str, str] = {}  # user_id -> session_id
        self.running = False
    
    async def start_server(self):
        """Start the WebSocket collaboration server"""
        self.running = True
        logger.info(f"Starting WebSocket collaboration server on {self.host}:{self.port}")
        
        async with serve(self.handle_connection, self.host, self.port):
            logger.info("WebSocket server started successfully")
            await asyncio.Future()  # Run forever
    
    async def stop_server(self):
        """Stop the WebSocket server"""
        self.running = False
        logger.info("Stopping WebSocket server")
    
    async def handle_connection(self, websocket, path):
        """Handle new WebSocket connection"""
        try:
            logger.info(f"New WebSocket connection from {websocket.remote_address}")
            
            # Wait for authentication
            auth_message = await websocket.recv()
            auth_data = json.loads(auth_message)
            
            if not await self.authenticate_user(websocket, auth_data):
                await websocket.close(code=1008, reason="Authentication failed")
                return
            
            user_id = auth_data['user_id']
            self.connected_clients[user_id] = websocket
            
            # Main connection loop
            async for message in websocket:
                try:
                    data = json.loads(message)
                    await self.handle_message(websocket, user_id, data)
                except json.JSONDecodeError:
                    logger.error(f"Invalid JSON received from {user_id}")
                except Exception as e:
                    logger.error(f"Error handling message from {user_id}: {e}")
        
        except ConnectionClosed:
            logger.info(f"WebSocket connection closed for user {user_id}")
        except Exception as e:
            logger.error(f"WebSocket error: {e}")
        finally:
            await self.disconnect_user(user_id)
    
    async def authenticate_user(self, websocket, auth_data: Dict[str, Any]) -> bool:
        """Authenticate user and check permissions"""
        try:
            user_id = auth_data.get('user_id')
            token = auth_data.get('token')
            dashboard_id = auth_data.get('dashboard_id')
            
            # In production, validate JWT token properly
            if not user_id or not token or not dashboard_id:
                return False
            
            # Get user from database
            user = self.db.get_user(user_id)
            if not user:
                return False
            
            # Update user online status
            user.is_online = True
            user.last_seen = datetime.now()
            self.db.save_user(user)
            
            return True
            
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False
    
    async def handle_message(self, websocket, user_id: str, data: Dict[str, Any]):
        """Handle incoming WebSocket message"""
        try:
            message_type = data.get('type')
            
            if message_type == 'join_session':
                await self.handle_join_session(websocket, user_id, data)
            
            elif message_type == 'leave_session':
                await self.handle_leave_session(user_id, data)
            
            elif message_type == 'add_comment':
                await self.handle_add_comment(websocket, user_id, data)
            
            elif message_type == 'edit_comment':
                await self.handle_edit_comment(websocket, user_id, data)
            
            elif message_type == 'delete_comment':
                await self.handle_delete_comment(websocket, user_id, data)
            
            elif message_type == 'cursor_move':
                await self.handle_cursor_move(user_id, data)
            
            elif message_type == 'typing':
                await self.handle_typing(user_id, data)
            
            elif message_type == 'share_dashboard':
                await self.handle_share_dashboard(user_id, data)
            
            else:
                logger.warning(f"Unknown message type: {message_type}")
                
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            await self.send_error(websocket, str(e))
    
    async def handle_join_session(self, websocket, user_id: str, data: Dict[str, Any]):
        """Handle user joining a collaboration session"""
        try:
            dashboard_id = data['dashboard_id']
            session_id = f"{dashboard_id}_{len(self.active_sessions)}"
            
            # Create or get session
            if session_id not in self.active_sessions:
                self.active_sessions[session_id] = CollaborationSession(
                    session_id=session_id,
                    dashboard_id=dashboard_id
                )
            
            session = self.active_sessions[session_id]
            user = self.db.get_user(user_id)
            
            if user:
                session.users[user_id] = user
                session.last_activity = datetime.now()
                self.user_sessions[user_id] = session_id
                
                # Load existing comments
                existing_comments = self.db.get_comments(dashboard_id)
                session.comments = [c.__dict__ for c in existing_comments]
                
                # Notify other users
                event = CollaborationEvent(
                    event_id=str(uuid.uuid4()),
                    event_type=CollaborationEventType.USER_JOINED,
                    session_id=session_id,
                    user_id=user_id,
                    data={'user': user.__dict__}
                )
                
                await self.broadcast_to_session(session_id, event.__dict__, exclude_user=user_id)
                
                # Send session info to joining user
                await self.send_message(websocket, {
                    'type': 'session_joined',
                    'session': session.__dict__,
                    'users': [u.__dict__ for u in session.users.values()],
                    'comments': session.comments
                })
                
                logger.info(f"User {user_id} joined session {session_id}")
                
        except Exception as e:
            logger.error(f"Error joining session: {e}")
    
    async def handle_leave_session(self, user_id: str, data: Dict[str, Any]):
        """Handle user leaving a collaboration session"""
        try:
            if user_id in self.user_sessions:
                session_id = self.user_sessions[user_id]
                if session_id in self.active_sessions:
                    session = self.active_sessions[session_id]
                    if user_id in session.users:
                        del session.users[user_id]
                    
                    # Notify other users
                    event = CollaborationEvent(
                        event_id=str(uuid.uuid4()),
                        event_type=CollaborationEventType.USER_LEFT,
                        session_id=session_id,
                        user_id=user_id,
                        data={}
                    )
                    
                    await self.broadcast_to_session(session_id, event.__dict__)
                    
                    # Clean up empty sessions
                    if not session.users:
                        del self.active_sessions[session_id]
                
                del self.user_sessions[user_id]
                logger.info(f"User {user_id} left session")
                
        except Exception as e:
            logger.error(f"Error leaving session: {e}")
    
    async def handle_add_comment(self, websocket, user_id: str, data: Dict[str, Any]):
        """Handle adding a new comment"""
        try:
            dashboard_id = data['dashboard_id']
            content = data['content']
            position = data.get('position')
            parent_comment_id = data.get('parent_comment_id')
            
            comment = Comment(
                comment_id=str(uuid.uuid4()),
                dashboard_id=dashboard_id,
                user_id=user_id,
                content=content,
                position=position,
                parent_comment_id=parent_comment_id
            )
            
            # Save to database
            self.db.save_comment(comment)
            
            # Update session
            session_id = self.user_sessions.get(user_id)
            if session_id and session_id in self.active_sessions:
                session = self.active_sessions[session_id]
                session.comments.append(comment.__dict__)
                session.last_activity = datetime.now()
            
            # Create event
            event = CollaborationEvent(
                event_id=str(uuid.uuid4()),
                event_type=CollaborationEventType.COMMENT_ADDED,
                session_id=session_id or "",
                user_id=user_id,
                data={'comment': comment.__dict__}
            )
            
            # Save event
            self.db.save_event(event)
            
            # Broadcast to session
            await self.broadcast_to_session(session_id, event.__dict__)
            
            # Send notification to mentioned users (simplified)
            if '@' in content:
                mentioned_users = self._extract_mentioned_users(content)
                await self._send_mention_notifications(comment, mentioned_users, dashboard_id)
            
            logger.info(f"Comment added by {user_id}")
            
        except Exception as e:
            logger.error(f"Error adding comment: {e}")
    
    async def handle_edit_comment(self, websocket, user_id: str, data: Dict[str, Any]):
        """Handle editing an existing comment"""
        try:
            comment_id = data['comment_id']
            new_content = data['content']
            
            # Update comment (simplified - in production, load and update properly)
            dashboard_id = data['dashboard_id']
            
            # Create event
            event = CollaborationEvent(
                event_id=str(uuid.uuid4()),
                event_type=CollaborationEventType.COMMENT_EDITED,
                session_id=self.user_sessions.get(user_id, ""),
                user_id=user_id,
                data={
                    'comment_id': comment_id,
                    'new_content': new_content,
                    'edited_at': datetime.now().isoformat()
                }
            )
            
            # Save event
            self.db.save_event(event)
            
            # Broadcast to session
            await self.broadcast_to_session(self.user_sessions.get(user_id), event.__dict__)
            
            logger.info(f"Comment {comment_id} edited by {user_id}")
            
        except Exception as e:
            logger.error(f"Error editing comment: {e}")
    
    async def handle_delete_comment(self, websocket, user_id: str, data: Dict[str, Any]):
        """Handle deleting a comment"""
        try:
            comment_id = data['comment_id']
            
            # Create event
            event = CollaborationEvent(
                event_id=str(uuid.uuid4()),
                event_type=CollaborationEventType.COMMENT_DELETED,
                session_id=self.user_sessions.get(user_id, ""),
                user_id=user_id,
                data={'comment_id': comment_id}
            )
            
            # Save event
            self.db.save_event(event)
            
            # Broadcast to session
            await self.broadcast_to_session(self.user_sessions.get(user_id), event.__dict__)
            
            logger.info(f"Comment {comment_id} deleted by {user_id}")
            
        except Exception as e:
            logger.error(f"Error deleting comment: {e}")
    
    async def handle_cursor_move(self, user_id: str, data: Dict[str, Any]):
        """Handle cursor movement updates"""
        try:
            session_id = self.user_sessions.get(user_id)
            if session_id and session_id in self.active_sessions:
                session = self.active_sessions[session_id]
                session.cursors[user_id] = data['position']
                
                # Broadcast cursor position to other users
                event = CollaborationEvent(
                    event_id=str(uuid.uuid4()),
                    event_type=CollaborationEventType.CURSOR_MOVED,
                    session_id=session_id,
                    user_id=user_id,
                    data={'position': data['position']}
                )
                
                await self.broadcast_to_session(session_id, event.__dict__, exclude_user=user_id)
                
        except Exception as e:
            logger.error(f"Error handling cursor move: {e}")
    
    async def handle_typing(self, user_id: str, data: Dict[str, Any]):
        """Handle typing indicators"""
        try:
            session_id = self.user_sessions.get(user_id)
            if session_id:
                event = CollaborationEvent(
                    event_id=str(uuid.uuid4()),
                    event_type=CollaborationEventType.USER_TYPING,
                    session_id=session_id,
                    user_id=user_id,
                    data={'is_typing': data.get('is_typing', False)}
                )
                
                await self.broadcast_to_session(session_id, event.__dict__, exclude_user=user_id)
                
        except Exception as e:
            logger.error(f"Error handling typing: {e}")
    
    async def handle_share_dashboard(self, user_id: str, data: Dict[str, Any]):
        """Handle dashboard sharing"""
        try:
            dashboard_id = data['dashboard_id']
            share_emails = data.get('emails', [])
            permissions = data.get('permissions', PermissionLevel.VIEWER.value)
            
            share_links = []
            for email in share_emails:
                share_id = str(uuid.uuid4())[:16]
                
                share_link = ShareLink(
                    share_id=share_id,
                    dashboard_id=dashboard_id,
                    created_by=user_id,
                    permissions=PermissionLevel(permissions),
                    expires_at=datetime.now() + timedelta(days=30)  # 30 days expiry
                )
                
                self.db.save_share_link(share_link)
                share_links.append({
                    'share_id': share_id,
                    'url': f"/share/{share_id}",
                    'permissions': permissions
                })
            
            # Create event
            event = CollaborationEvent(
                event_id=str(uuid.uuid4()),
                event_type=CollaborationEventType.DASHBOARD_SHARED,
                session_id=self.user_sessions.get(user_id, ""),
                user_id=user_id,
                data={'share_links': share_links}
            )
            
            self.db.save_event(event)
            
            logger.info(f"Dashboard {dashboard_id} shared by {user_id}")
            
        except Exception as e:
            logger.error(f"Error sharing dashboard: {e}")
    
    async def send_message(self, websocket, message: Dict[str, Any]):
        """Send message to specific WebSocket client"""
        try:
            await websocket.send(json.dumps(message))
        except Exception as e:
            logger.error(f"Error sending message: {e}")
    
    async def broadcast_to_session(self, session_id: str, message: Dict[str, Any], exclude_user: str = None):
        """Broadcast message to all users in a session"""
        if session_id not in self.active_sessions:
            return
        
        session = self.active_sessions[session_id]
        disconnected_users = []
        
        for user_id, websocket in self.connected_clients.items():
            if user_id in session.users and user_id != exclude_user:
                try:
                    await websocket.send(json.dumps({
                        'type': 'collaboration_event',
                        **message
                    }))
                except Exception as e:
                    logger.error(f"Failed to send to user {user_id}: {e}")
                    disconnected_users.append(user_id)
        
        # Clean up disconnected users
        for user_id in disconnected_users:
            await self.disconnect_user(user_id)
    
    async def send_error(self, websocket, error_message: str):
        """Send error message to client"""
        try:
            await websocket.send(json.dumps({
                'type': 'error',
                'message': error_message
            }))
        except Exception as e:
            logger.error(f"Failed to send error: {e}")
    
    async def disconnect_user(self, user_id: str):
        """Handle user disconnection"""
        try:
            if user_id in self.connected_clients:
                del self.connected_clients[user_id]
            
            # Update user online status
            user = self.db.get_user(user_id)
            if user:
                user.is_online = False
                user.last_seen = datetime.now()
                self.db.save_user(user)
            
            # Leave session
            await self.handle_leave_session(user_id, {})
            
        except Exception as e:
            logger.error(f"Error disconnecting user {user_id}: {e}")
    
    def _extract_mentioned_users(self, content: str) -> List[str]:
        """Extract @mentioned usernames from comment content"""
        import re
        mentions = re.findall(r'@(\w+)', content)
        return mentions
    
    async def _send_mention_notifications(self, comment: Comment, mentioned_users: List[str], dashboard_id: str):
        """Send notifications to mentioned users"""
        try:
            # In production, resolve usernames to user IDs and send notifications
            # This is simplified implementation
            for username in mentioned_users:
                # Find user by username and send notification
                # await self.notification_service.send_mention_notification(...)
                pass
                
        except Exception as e:
            logger.error(f"Error sending mention notifications: {e}")

class CollaborationManager:
    """High-level collaboration management"""
    
    def __init__(self, websocket_server: WebSocketCollaborationServer):
        self.websocket_server = websocket_server
        self.db = CollaborationDatabase()
        self.notification_service = NotificationService()
    
    async def share_dashboard(self, dashboard_id: str, creator_id: str, 
                            share_config: Dict[str, Any]) -> List[str]:
        """Share dashboard with users and generate share links"""
        try:
            share_ids = []
            
            # Share with specific users
            if 'user_ids' in share_config:
                for user_id in share_config['user_ids']:
                    # Create share link for each user
                    share_id = str(uuid.uuid4())[:16]
                    share_link = ShareLink(
                        share_id=share_id,
                        dashboard_id=dashboard_id,
                        created_by=creator_id,
                        permissions=PermissionLevel(share_config.get('permissions', 'viewer')),
                        expires_at=datetime.now() + timedelta(days=30)
                    )
                    
                    self.db.save_share_link(share_link)
                    share_ids.append(share_id)
                    
                    # Send email notification to user
                    user = self.db.get_user(user_id)
                    if user and user.email:
                        await self.notification_service.send_email_notification(
                            user.email,
                            f"You've been shared access to a dashboard",
                            f"You have been granted {share_link.permissions.value} access to dashboard {dashboard_id}"
                        )
            
            # Generate public share link
            if share_config.get('public', False):
                share_id = str(uuid.uuid4())[:16]
                share_link = ShareLink(
                    share_id=share_id,
                    dashboard_id=dashboard_id,
                    created_by=creator_id,
                    permissions=PermissionLevel(share_config.get('permissions', 'viewer')),
                    password_protected=share_config.get('password_protected', False),
                    expires_at=datetime.now() + timedelta(days=share_config.get('expiry_days', 30))
                )
                
                if share_config.get('password_protected'):
                    # Hash password (simplified)
                    import bcrypt
                    password = share_config.get('password', '')
                    share_link.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                
                self.db.save_share_link(share_link)
                share_ids.append(share_id)
            
            return share_ids
            
        except Exception as e:
            logger.error(f"Error sharing dashboard: {e}")
            raise
    
    def get_dashboard_collaborators(self, dashboard_id: str) -> List[User]:
        """Get list of collaborators for a dashboard"""
        try:
            # This would need to be implemented to query the database for users
            # who have access to the dashboard based on share links and permissions
            # For now, return empty list
            return []
            
        except Exception as e:
            logger.error(f"Error getting collaborators: {e}")
            return []
    
    async def create_dashboard_template(self, dashboard_id: str, template_name: str, 
                                      created_by: str) -> str:
        """Create a template from existing dashboard"""
        try:
            template_id = str(uuid.uuid4())[:16]
            
            # In production, this would copy dashboard configuration and data
            # and create a template that can be shared or used as starting point
            
            logger.info(f"Created template {template_id} from dashboard {dashboard_id}")
            return template_id
            
        except Exception as e:
            logger.error(f"Error creating template: {e}")
            raise

# Export main classes
__all__ = [
    'CollaborationManager',
    'WebSocketCollaborationServer',
    'CollaborationDatabase',
    'NotificationService',
    'User',
    'CollaborationSession',
    'Comment',
    'ShareLink',
    'CollaborationEvent',
    'PermissionLevel',
    'CollaborationEventType'
]