"""
Enhanced Data Connectors for PowerPy
Supports PostgreSQL, MySQL, MongoDB, Redis, and more
"""

import pandas as pd
import psycopg2
import pymongo
import pymysql
import redis
import json
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class DatabaseConfig:
    """Database configuration schema"""
    connection_type: str
    host: str
    port: int
    database: str
    username: str
    password: str
    ssl_enabled: bool = False
    connection_pool_size: int = 5

class BaseConnector(ABC):
    """Base connector interface"""
    
    @abstractmethod
    def connect(self) -> bool:
        """Establish database connection"""
        pass
    
    @abstractmethod
    def fetch_data(self, query: str, limit: int = 1000) -> pd.DataFrame:
        """Fetch data using query"""
        pass
    
    @abstractmethod
    def get_schema(self) -> Dict:
        """Get database schema information"""
        pass
    
    @abstractmethod
    def disconnect(self):
        """Close database connection"""
        pass

class PostgreSQLConnector(BaseConnector):
    """PostgreSQL database connector"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connection = None
    
    def connect(self) -> bool:
        """Connect to PostgreSQL database"""
        try:
            self.connection = psycopg2.connect(
                host=self.config.host,
                port=self.config.port,
                database=self.config.database,
                user=self.config.username,
                password=self.config.password,
                sslmode='require' if self.config.ssl_enabled else 'disable'
            )
            return True
        except Exception as e:
            # Re-raise exception with clear message
            raise Exception(f"PostgreSQL connection failed: {str(e)}")
    
    def fetch_data(self, query: str, limit: int = 1000) -> pd.DataFrame:
        """Fetch data from PostgreSQL"""
        if not self.connection:
            raise ConnectionError("Not connected to database")
        
        # Add limit if not specified
        if 'limit' not in query.lower():
            query = f"{query} LIMIT {limit}"
        
        df = pd.read_sql(query, self.connection)
        return df
    
    def get_schema(self) -> Dict:
        """Get PostgreSQL schema"""
        if not self.connection:
            raise ConnectionError("Not connected to database")
        
        cursor = self.connection.cursor()
        
        # Get tables
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = [row[0] for row in cursor.fetchall()]
        
        # Get columns for each table
        schema = {}
        for table in tables:
            cursor.execute("""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_name = %s
            """, (table,))
            
            columns = []
            for row in cursor.fetchall():
                columns.append({
                    'name': row[0],
                    'type': row[1],
                    'nullable': row[2] == 'YES'
                })
            
            schema[table] = columns
        
        return schema
    
    def disconnect(self):
        """Close PostgreSQL connection"""
        if self.connection:
            self.connection.close()

class MySQLConnector(BaseConnector):
    """MySQL database connector"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connection = None
    
    def connect(self) -> bool:
        """Connect to MySQL database"""
        try:
            self.connection = pymysql.connect(
                host=self.config.host,
                port=self.config.port,
                user=self.config.username,
                password=self.config.password,
                database=self.config.database,
                ssl={'ssl': {'ssl': 'required'}} if self.config.ssl_enabled else None
            )
            return True
        except Exception as e:
            print(f"MySQL connection failed: {e}")
            return False
    
    def fetch_data(self, query: str, limit: int = 1000) -> pd.DataFrame:
        """Fetch data from MySQL"""
        if not self.connection:
            raise ConnectionError("Not connected to database")
        
        # Add limit if not specified
        if 'limit' not in query.lower():
            query = f"{query} LIMIT {limit}"
        
        df = pd.read_sql(query, self.connection)
        return df
    
    def get_schema(self) -> Dict:
        """Get MySQL schema"""
        if not self.connection:
            raise ConnectionError("Not connected to database")
        
        cursor = self.connection.cursor()
        
        # Get tables
        cursor.execute("SHOW TABLES")
        tables = [row[0] for row in cursor.fetchall()]
        
        # Get columns for each table
        schema = {}
        for table in tables:
            cursor.execute(f"DESCRIBE {table}")
            
            columns = []
            for row in cursor.fetchall():
                columns.append({
                    'name': row[0],
                    'type': row[1],
                    'nullable': row[6] == 'YES'
                })
            
            schema[table] = columns
        
        return schema
    
    def disconnect(self):
        """Close MySQL connection"""
        if self.connection:
            self.connection.close()

class MongoDBConnector(BaseConnector):
    """MongoDB connector"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connection = None
        self.db = None
    
    def connect(self) -> bool:
        """Connect to MongoDB"""
        try:
            # Build connection string
            connection_string = f"mongodb://{self.config.username}:{self.config.password}@{self.config.host}:{self.config.port}/{self.config.database}"
            if self.config.ssl_enabled:
                connection_string = f"mongodb+srv://{self.config.username}:{self.config.password}@{self.config.host}/{self.config.database}?retryWrites=true&w=majority"
            
            self.connection = pymongo.MongoClient(connection_string)
            self.db = self.connection[self.config.database]
            return True
        except Exception as e:
            print(f"MongoDB connection failed: {e}")
            return False
    
    def fetch_data(self, query: str, limit: int = 1000) -> pd.DataFrame:
        """Fetch data from MongoDB"""
        if not self.connection:
            raise ConnectionError("Not connected to database")
        
        # Parse query (simplified MongoDB query parsing)
        # In practice, you'd need more sophisticated query parsing
        query_parts = query.split()
        
        # For simplicity, assume format: SELECT * FROM collection WHERE condition
        if len(query_parts) >= 4 and query_parts[0].lower() == 'select':
            collection = query_parts[3]  # collection name
            
            # Convert to MongoDB query (this is simplified)
            mongo_query = {}
            
            # Execute query
            cursor = self.db[collection].find(mongo_query).limit(limit)
            data = list(cursor)
            
            # Convert to DataFrame
            if data:
                df = pd.json_normalize(data)
                return df
            else:
                return pd.DataFrame()
        
        raise ValueError("Invalid MongoDB query format. Use: SELECT * FROM collection")
    
    def get_schema(self) -> Dict:
        """Get MongoDB collections and structure"""
        if not self.connection:
            raise ConnectionError("Not connected to database")
        
        collections = self.db.list_collection_names()
        schema = {}
        
        for collection in collections:
            # Get sample document to infer structure
            sample = self.db[collection].find_one()
            if sample:
                schema[collection] = {
                    'sample_document': sample,
                    'document_count': self.db[collection].count_documents({})
                }
        
        return schema
    
    def disconnect(self):
        """Close MongoDB connection"""
        if self.connection:
            self.connection.close()

class RedisConnector(BaseConnector):
    """Redis connector for key-value data"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connection = None
    
    def connect(self) -> bool:
        """Connect to Redis"""
        try:
            self.connection = redis.Redis(
                host=self.config.host,
                port=self.config.port,
                password=self.config.password if self.config.password else None,
                ssl=self.config.ssl_enabled,
                decode_responses=True
            )
            # Test connection
            self.connection.ping()
            return True
        except Exception as e:
            print(f"Redis connection failed: {e}")
            return False
    
    def fetch_data(self, query: str, limit: int = 1000) -> pd.DataFrame:
        """Fetch data from Redis"""
        if not self.connection:
            raise ConnectionError("Not connected to database")
        
        # Parse simple Redis query
        if query.startswith("GET "):
            key_pattern = query[4:]
            keys = self.connection.keys(key_pattern)[:limit]
            
            data = []
            for key in keys:
                value = self.connection.get(key)
                data.append({'key': key, 'value': value})
            
            return pd.DataFrame(data)
        
        raise ValueError("Invalid Redis query. Use: GET key_pattern")
    
    def get_schema(self) -> Dict:
        """Get Redis info"""
        if not self.connection:
            raise ConnectionError("Not connected to database")
        
        info = self.connection.info()
        
        # Get sample keys
        keys = self.connection.keys('*')[:100]
        
        return {
            'redis_info': {
                'version': info.get('redis_version'),
                'memory_usage': info.get('used_memory_human'),
                'connected_clients': info.get('connected_clients'),
                'total_commands_processed': info.get('total_commands_processed')
            },
            'sample_keys': keys
        }
    
    def disconnect(self):
        """Close Redis connection"""
        if self.connection:
            self.connection.close()

class ConnectorFactory:
    """Factory for creating database connectors"""
    
    @staticmethod
    def create_connector(config: DatabaseConfig) -> BaseConnector:
        """Create appropriate connector based on connection type"""
        
        if config.connection_type.lower() == 'postgresql':
            return PostgreSQLConnector(config)
        elif config.connection_type.lower() == 'mysql':
            return MySQLConnector(config)
        elif config.connection_type.lower() == 'mongodb':
            return MongoDBConnector(config)
        elif config.connection_type.lower() == 'redis':
            return RedisConnector(config)
        else:
            raise ValueError(f"Unsupported connection type: {config.connection_type}")

# Example usage and configuration
EXAMPLE_CONFIGS = {
    'postgresql': DatabaseConfig(
        connection_type='postgresql',
        host='localhost',
        port=5432,
        database='mydb',
        username='user',
        password='password'
    ),
    'mysql': DatabaseConfig(
        connection_type='mysql',
        host='localhost',
        port=3306,
        database='mydb',
        username='user',
        password='password'
    ),
    'mongodb': DatabaseConfig(
        connection_type='mongodb',
        host='localhost',
        port=27017,
        database='mydb',
        username='user',
        password='password'
    ),
    'redis': DatabaseConfig(
        connection_type='redis',
        host='localhost',
        port=6379,
        database=0,
        username='',
        password=''
    )
}

def test_connectors():
    """Test all connectors (for development)"""
    print("Testing PowerPy Database Connectors...")
    
    for conn_type, config in EXAMPLE_CONFIGS.items():
        print(f"\n--- Testing {conn_type.upper()} Connector ---")
        
        try:
            connector = ConnectorFactory.create_connector(config)
            
            if connector.connect():
                print("✅ Connection successful")
                
                # Test schema retrieval
                try:
                    schema = connector.get_schema()
                    print(f"📊 Schema retrieved: {len(schema)} tables/collections")
                except Exception as e:
                    print(f"⚠️ Schema retrieval failed: {e}")
                
                # Test data fetch
                try:
                    if conn_type == 'redis':
                        test_query = "GET *"
                    elif conn_type == 'mongodb':
                        test_query = "SELECT * FROM test_collection"
                    else:
                        test_query = f"SELECT * FROM {conn_type}_test_table LIMIT 10"
                    
                    data = connector.fetch_data(test_query, 10)
                    print(f"📈 Data fetched: {len(data)} rows")
                except Exception as e:
                    print(f"⚠️ Data fetch test failed: {e}")
                
                connector.disconnect()
                print("🔌 Disconnected successfully")
            
        except Exception as e:
            print(f"❌ {conn_type.upper()} connector test failed: {e}")

if __name__ == "__main__":
    test_connectors()