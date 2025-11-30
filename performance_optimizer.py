"""
PowerPy Phase 4 - Performance Optimization & Caching System
Advanced caching, query optimization, and background processing for enterprise performance
"""

import asyncio
import redis
import hashlib
import pickle
import time
import json
from typing import Dict, List, Any, Optional, Callable, Union, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import threading
from pathlib import Path
import gzip
import lz4.frame
from functools import wraps, lru_cache

# Async processing
import aioredis
import asyncpg
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing as mp

# Database optimization
from sqlalchemy import create_engine, text, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool, StaticPool
import pandas as pd

# Monitoring and metrics
from prometheus_client import Counter, Histogram, Gauge, generate_latest
import structlog

# Configure logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

class CacheLevel(Enum):
    """Cache levels"""
    MEMORY = "memory"
    REDIS = "redis"
    DISK = "disk"
    CDN = "cdn"

class CacheStrategy(Enum):
    """Cache strategies"""
    LRU = "lru"  # Least Recently Used
    LFU = "lfu"  # Least Frequently Used
    TTL = "ttl"  # Time To Live
    WRITE_THROUGH = "write_through"
    WRITE_BEHIND = "write_behind"

class QueryOptimizationLevel(Enum):
    """Query optimization levels"""
    NONE = "none"
    BASIC = "basic"
    AGGRESSIVE = "aggressive"
    FULL = "full"

@dataclass
class CacheConfig:
    """Cache configuration"""
    name: str
    level: CacheLevel
    strategy: CacheStrategy
    max_size: int = 1000  # Maximum number of items
    ttl_seconds: int = 3600  # Time to live
    compression: bool = False
    compression_algorithm: str = "gzip"  # gzip, lz4, none
    compression_threshold: int = 1024  # Compress if larger than this (bytes)

@dataclass
class QueryOptimization:
    """Query optimization parameters"""
    level: QueryOptimizationLevel = QueryOptimizationLevel.BASIC
    use_indexes: bool = True
    use_materialized_views: bool = True
    use_query_cache: bool = True
    parallel_execution: bool = True
    max_workers: int = 4
    batch_size: int = 1000
    timeout_seconds: int = 30

@dataclass
class PerformanceMetrics:
    """Performance metrics"""
    cache_hits: int = 0
    cache_misses: int = 0
    query_execution_time: float = 0.0
    data_processing_time: float = 0.0
    memory_usage_mb: float = 0.0
    cpu_usage_percent: float = 0.0
    io_operations: int = 0
    cache_size: int = 0
    active_connections: int = 0

class CompressionManager:
    """Manage data compression for cache"""
    
    @staticmethod
    def compress_data(data: Any, algorithm: str = "gzip", threshold: int = 1024) -> Tuple[bytes, bool]:
        """Compress data if above threshold"""
        try:
            # Serialize data
            serialized = pickle.dumps(data)
            
            # Only compress if data is large enough
            if len(serialized) < threshold:
                return serialized, False
            
            # Apply compression
            if algorithm == "gzip":
                compressed = gzip.compress(serialized)
            elif algorithm == "lz4":
                compressed = lz4.frame.compress(serialized)
            else:
                return serialized, False
            
            logger.debug(f"Compressed data from {len(serialized)} to {len(compressed)} bytes")
            return compressed, True
            
        except Exception as e:
            logger.error(f"Compression failed: {e}")
            # Return uncompressed data on failure
            return pickle.dumps(data), False
    
    @staticmethod
    def decompress_data(compressed_data: bytes, algorithm: str = "gzip") -> Any:
        """Decompress data"""
        try:
            # Try to decompress
            if algorithm == "gzip":
                decompressed = gzip.decompress(compressed_data)
            elif algorithm == "lz4":
                decompressed = lz4.frame.decompress(compressed_data)
            else:
                # Assume uncompressed
                decompressed = compressed_data
            
            # Deserialize
            return pickle.loads(decompressed)
            
        except Exception as e:
            logger.error(f"Decompression failed: {e}")
            # Try to deserialize as uncompressed
            try:
                return pickle.loads(compressed_data)
            except:
                raise ValueError("Failed to decompress or deserialize data")

class MemoryCache:
    """In-memory cache implementation"""
    
    def __init__(self, config: CacheConfig):
        self.config = config
        self._cache: Dict[str, Any] = {}
        self._access_times: Dict[str, datetime] = {}
        self._access_counts: Dict[str, int] = {}
        self._lock = threading.RLock()
        self._hits = 0
        self._misses = 0
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from cache"""
        with self._lock:
            if key in self._cache:
                # Update access statistics
                self._access_times[key] = datetime.now()
                self._access_counts[key] = self._access_counts.get(key, 0) + 1
                self._hits += 1
                
                # Check TTL
                if self.config.strategy == CacheStrategy.TTL:
                    access_time = self._access_times[key]
                    if datetime.now() - access_time > timedelta(seconds=self.config.ttl_seconds):
                        del self._cache[key]
                        del self._access_times[key]
                        del self._access_counts[key]
                        self._misses += 1
                        return None
                
                return self._cache[key]
            
            self._misses += 1
            return None
    
    def set(self, key: str, value: Any) -> None:
        """Set item in cache"""
        with self._lock:
            # Apply compression if configured
            if self.config.compression and self.config.compression_algorithm != "none":
                compressed_value, was_compressed = CompressionManager.compress_data(
                    value, self.config.compression_algorithm, self.config.compression_threshold
                )
                if was_compressed:
                    value = compressed_value
            
            # Check cache size and evict if necessary
            if len(self._cache) >= self.config.max_size:
                self._evict_items()
            
            self._cache[key] = value
            self._access_times[key] = datetime.now()
            self._access_counts[key] = 0
    
    def _evict_items(self) -> None:
        """Evict items based on strategy"""
        if not self._cache:
            return
        
        if self.config.strategy == CacheStrategy.LRU:
            # Remove least recently used
            oldest_key = min(self._access_times.keys(), 
                           key=lambda k: self._access_times[k])
        elif self.config.strategy == CacheStrategy.LFU:
            # Remove least frequently used
            least_frequent_key = min(self._access_counts.keys(),
                                   key=lambda k: self._access_counts[k])
            oldest_key = least_frequent_key
        else:
            # TTL strategy - remove expired items
            expired_keys = [
                key for key, access_time in self._access_times.items()
                if datetime.now() - access_time > timedelta(seconds=self.config.ttl_seconds)
            ]
            if expired_keys:
                oldest_key = expired_keys[0]
            else:
                # If no expired items, remove randomly
                oldest_key = next(iter(self._cache.keys()))
        
        del self._cache[oldest_key]
        del self._access_times[oldest_key]
        del self._access_counts[oldest_key]
        
        logger.debug(f"Evicted key: {oldest_key}")
    
    def clear(self) -> None:
        """Clear all cache entries"""
        with self._lock:
            self._cache.clear()
            self._access_times.clear()
            self._access_counts.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self._lock:
            total_requests = self._hits + self._misses
            hit_rate = self._hits / total_requests if total_requests > 0 else 0
            
            return {
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate": hit_rate,
                "size": len(self._cache),
                "max_size": self.config.max_size,
                "utilization": len(self._cache) / self.config.max_size if self.config.max_size > 0 else 0
            }

class RedisCache:
    """Redis-based distributed cache"""
    
    def __init__(self, config: CacheConfig, redis_url: str = "redis://localhost:6379/0"):
        self.config = config
        self.redis_url = redis_url
        self._redis = None
        self._hits = 0
        self._misses = 0
    
    async def connect(self):
        """Connect to Redis"""
        try:
            self._redis = await aioredis.from_url(self.redis_url)
            await self._redis.ping()
            logger.info("Connected to Redis cache")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    async def get(self, key: str) -> Optional[Any]:
        """Get item from Redis cache"""
        try:
            if not self._redis:
                await self.connect()
            
            data = await self._redis.get(key)
            if data:
                self._hits += 1
                
                # Decompress if necessary
                if self.config.compression and self.config.compression_algorithm != "none":
                    return CompressionManager.decompress_data(data, self.config.compression_algorithm)
                else:
                    return pickle.loads(data)
            
            self._misses += 1
            return None
            
        except Exception as e:
            logger.error(f"Redis GET failed for key {key}: {e}")
            self._misses += 1
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set item in Redis cache"""
        try:
            if not self._redis:
                await self.connect()
            
            # Apply compression if configured
            if self.config.compression and self.config.compression_algorithm != "none":
                value, was_compressed = CompressionManager.compress_data(
                    value, self.config.compression_algorithm, self.config.compression_threshold
                )
            
            # Serialize for Redis
            if isinstance(value, bytes):
                serialized_value = value
            else:
                serialized_value = pickle.dumps(value)
            
            # Set TTL
            expire_seconds = ttl or self.config.ttl_seconds
            
            await self._redis.setex(key, expire_seconds, serialized_value)
            
        except Exception as e:
            logger.error(f"Redis SET failed for key {key}: {e}")
    
    async def delete(self, key: str) -> None:
        """Delete item from Redis cache"""
        try:
            if not self._redis:
                await self.connect()
            
            await self._redis.delete(key)
            
        except Exception as e:
            logger.error(f"Redis DELETE failed for key {key}: {e}")
    
    async def clear_pattern(self, pattern: str) -> None:
        """Clear all keys matching pattern"""
        try:
            if not self._redis:
                await self.connect()
            
            keys = await self._redis.keys(pattern)
            if keys:
                await self._redis.delete(*keys)
            
        except Exception as e:
            logger.error(f"Redis pattern clear failed for pattern {pattern}: {e}")
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get Redis cache statistics"""
        try:
            if not self._redis:
                await self.connect()
            
            info = await self._redis.info()
            total_requests = self._hits + self._misses
            hit_rate = self._hits / total_requests if total_requests > 0 else 0
            
            return {
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate": hit_rate,
                "connected_clients": info.get("connected_clients", 0),
                "used_memory_mb": info.get("used_memory", 0) / 1024 / 1024,
                "total_commands_processed": info.get("total_commands_processed", 0),
                "keyspace_hits": info.get("keyspace_hits", 0),
                "keyspace_misses": info.get("keyspace_misses", 0)
            }
            
        except Exception as e:
            logger.error(f"Failed to get Redis stats: {e}")
            return {}

class DiskCache:
    """Disk-based cache for large data"""
    
    def __init__(self, config: CacheConfig, cache_dir: str = "cache"):
        self.config = config
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self._hits = 0
        self._misses = 0
        self._index_file = self.cache_dir / "index.json"
        self._index: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.RLock()
        self._load_index()
    
    def _load_index(self):
        """Load cache index"""
        try:
            if self._index_file.exists():
                with open(self._index_file, 'r') as f:
                    self._index = json.load(f)
        except Exception as e:
            logger.error(f"Failed to load cache index: {e}")
            self._index = {}
    
    def _save_index(self):
        """Save cache index"""
        try:
            with open(self._index_file, 'w') as f:
                json.dump(self._index, f, default=str)
        except Exception as e:
            logger.error(f"Failed to save cache index: {e}")
    
    def _get_file_path(self, key: str) -> Path:
        """Get file path for cache key"""
        key_hash = hashlib.sha256(key.encode()).hexdigest()
        return self.cache_dir / f"{key_hash}.cache"
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from disk cache"""
        with self._lock:
            try:
                if key not in self._index:
                    self._misses += 1
                    return None
                
                file_path = self._get_file_path(key)
                if not file_path.exists():
                    # Clean up stale index entry
                    del self._index[key]
                    self._save_index()
                    self._misses += 1
                    return None
                
                # Check TTL
                if self.config.strategy == CacheStrategy.TTL:
                    cached_info = self._index[key]
                    if 'timestamp' in cached_info:
                        cached_time = datetime.fromisoformat(cached_info['timestamp'])
                        if datetime.now() - cached_time > timedelta(seconds=self.config.ttl_seconds):
                            file_path.unlink(missing_ok=True)
                            del self._index[key]
                            self._save_index()
                            self._misses += 1
                            return None
                
                # Read and decompress data
                with open(file_path, 'rb') as f:
                    compressed_data = f.read()
                
                if self.config.compression and self.config.compression_algorithm != "none":
                    data = CompressionManager.decompress_data(compressed_data, self.config.compression_algorithm)
                else:
                    data = pickle.loads(compressed_data)
                
                # Update access time
                self._index[key]['last_accessed'] = datetime.now().isoformat()
                self._save_index()
                
                self._hits += 1
                return data
                
            except Exception as e:
                logger.error(f"Disk cache GET failed for key {key}: {e}")
                self._misses += 1
                return None
    
    def set(self, key: str, value: Any) -> None:
        """Set item in disk cache"""
        with self._lock:
            try:
                # Check cache size and clean up if necessary
                if len(self._index) >= self.config.max_size:
                    self._evict_oldest()
                
                # Apply compression
                if self.config.compression and self.config.compression_algorithm != "none":
                    compressed_value, was_compressed = CompressionManager.compress_data(
                        value, self.config.compression_algorithm, self.config.compression_threshold
                    )
                    if was_compressed:
                        value = compressed_value
                
                # Serialize
                if isinstance(value, bytes):
                    serialized_value = value
                else:
                    serialized_value = pickle.dumps(value)
                
                # Write to file
                file_path = self._get_file_path(key)
                with open(file_path, 'wb') as f:
                    f.write(serialized_value)
                
                # Update index
                self._index[key] = {
                    'created': datetime.now().isoformat(),
                    'last_accessed': datetime.now().isoformat(),
                    'size_bytes': len(serialized_value),
                    'compressed': self.config.compression
                }
                
                self._save_index()
                
            except Exception as e:
                logger.error(f"Disk cache SET failed for key {key}: {e}")
    
    def _evict_oldest(self):
        """Evict oldest cache entries"""
        if not self._index:
            return
        
        # Sort by last access time
        oldest_key = min(self._index.keys(),
                        key=lambda k: self._index[k].get('last_accessed', ''))
        
        # Delete file and index entry
        file_path = self._get_file_path(oldest_key)
        file_path.unlink(missing_ok=True)
        del self._index[oldest_key]
        
        self._save_index()
        logger.debug(f"Evicted disk cache key: {oldest_key}")
    
    def clear(self) -> None:
        """Clear all disk cache entries"""
        with self._lock:
            try:
                # Remove all cache files
                for cache_file in self.cache_dir.glob("*.cache"):
                    cache_file.unlink(missing_ok=True)
                
                # Clear index
                self._index.clear()
                self._save_index()
                
            except Exception as e:
                logger.error(f"Failed to clear disk cache: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get disk cache statistics"""
        with self._lock:
            total_size = sum(info.get('size_bytes', 0) for info in self._index.values())
            total_requests = self._hits + self._misses
            hit_rate = self._hits / total_requests if total_requests > 0 else 0
            
            return {
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate": hit_rate,
                "size": len(self._index),
                "max_size": self.config.max_size,
                "total_size_mb": total_size / 1024 / 1024,
                "utilization": len(self._index) / self.config.max_size if self.config.max_size > 0 else 0
            }

class QueryOptimizer:
    """Advanced query optimizer"""
    
    def __init__(self, optimization: QueryOptimization):
        self.optimization = optimization
        self.query_cache = {}
        self._stats = {
            "queries_optimized": 0,
            "queries_cached": 0,
            "average_execution_time": 0.0,
            "cache_hit_rate": 0.0
        }
    
    def optimize_query(self, query: str, parameters: Dict[str, Any] = None) -> str:
        """Optimize SQL query"""
        try:
            if self.optimization.level == QueryOptimizationLevel.NONE:
                return query
            
            optimized_query = query
            
            # Basic optimizations
            if self.optimization.level in [QueryOptimizationLevel.BASIC, QueryOptimizationLevel.AGGRESSIVE, QueryOptimizationLevel.FULL]:
                # Remove unnecessary whitespace
                optimized_query = ' '.join(optimized_query.split())
                
                # Add explicit limits if missing
                if 'limit' not in optimized_query.lower():
                    optimized_query += f" LIMIT {self.optimization.batch_size}"
            
            # Aggressive optimizations
            if self.optimization.level in [QueryOptimizationLevel.AGGRESSIVE, QueryOptimizationLevel.FULL]:
                # Add query hints for specific databases
                if 'mysql' in str.lower(query):
                    optimized_query = f"/*+ MAX_EXECUTION_TIME={self.optimization.timeout_seconds*1000} */ {optimized_query}"
                elif 'postgres' in str.lower(query):
                    optimized_query = f"SET statement_timeout = '{self.optimization.timeout_seconds}s'; {optimized_query}; SET statement_timeout = '0';"
            
            # Full optimizations
            if self.optimization.level == QueryOptimizationLevel.FULL:
                # Analyze query complexity
                if self._is_complex_query(optimized_query):
                    # Suggest materialized view creation
                    if self.optimization.use_materialized_views:
                        self._suggest_materialized_view(optimized_query)
                
                # Add query plan hints
                optimized_query = self._add_plan_hints(optimized_query)
            
            self._stats["queries_optimized"] += 1
            return optimized_query
            
        except Exception as e:
            logger.error(f"Query optimization failed: {e}")
            return query
    
    def _is_complex_query(self, query: str) -> bool:
        """Determine if query is complex and might benefit from optimization"""
        complex_indicators = [
            'join', 'group by', 'order by', 'having', 'subquery',
            'union', 'distinct', 'case when'
        ]
        
        query_lower = query.lower()
        complexity_score = sum(1 for indicator in complex_indicators if indicator in query_lower)
        
        return complexity_score >= 2
    
    def _suggest_materialized_view(self, query: str) -> None:
        """Suggest creating materialized view for complex queries"""
        try:
            # Extract table name and create materialized view suggestion
            from_line = query.lower().find('from')
            if from_line != -1:
                rest_of_query = query[from_line:]
                # Simple heuristic - could be much more sophisticated
                logger.info(f"Consider creating materialized view for query: {rest_of_query[:100]}...")
                
        except Exception as e:
            logger.error(f"Materialized view suggestion failed: {e}")
    
    def _add_plan_hints(self, query: str) -> str:
        """Add query plan optimization hints"""
        # This is database-specific and would need actual implementation
        # For now, return the query unchanged
        return query
    
    def get_cached_result(self, query: str, parameters: Dict[str, Any] = None) -> Optional[Any]:
        """Get cached query result"""
        if not self.optimization.use_query_cache:
            return None
        
        try:
            cache_key = self._generate_cache_key(query, parameters)
            return self.query_cache.get(cache_key)
            
        except Exception as e:
            logger.error(f"Cache retrieval failed: {e}")
            return None
    
    def cache_result(self, query: str, result: Any, parameters: Dict[str, Any] = None) -> None:
        """Cache query result"""
        if not self.optimization.use_query_cache:
            return
        
        try:
            cache_key = self._generate_cache_key(query, parameters)
            self.query_cache[cache_key] = result
            
            # Limit cache size
            if len(self.query_cache) > 1000:
                # Remove oldest entries
                oldest_key = min(self.query_cache.keys())
                del self.query_cache[oldest_key]
            
            self._stats["queries_cached"] += 1
            
        except Exception as e:
            logger.error(f"Cache storage failed: {e}")
    
    def _generate_cache_key(self, query: str, parameters: Dict[str, Any] = None) -> str:
        """Generate cache key for query"""
        query_hash = hashlib.sha256(query.encode()).hexdigest()
        param_hash = hashlib.sha256(json.dumps(parameters or {}, sort_keys=True).encode()).hexdigest()
        return f"{query_hash}_{param_hash}"

class BackgroundProcessor:
    """Background task processor"""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.thread_executor = ThreadPoolExecutor(max_workers=max_workers)
        self.process_executor = ProcessPoolExecutor(max_workers=max_workers)
        self.active_tasks: Dict[str, asyncio.Task] = {}
        self.completed_tasks: Dict[str, Any] = {}
        self._lock = threading.RLock()
    
    async def submit_task(self, task_id: str, task_func: Callable, *args, **kwargs) -> str:
        """Submit task for background processing"""
        try:
            task = asyncio.create_task(self._run_task(task_id, task_func, *args, **kwargs))
            self.active_tasks[task_id] = task
            
            logger.info(f"Submitted background task: {task_id}")
            return task_id
            
        except Exception as e:
            logger.error(f"Failed to submit task {task_id}: {e}")
            raise
    
    async def _run_task(self, task_id: str, task_func: Callable, *args, **kwargs) -> Any:
        """Run task in background"""
        try:
            # Check if function is CPU-intensive
            if self._is_cpu_intensive(task_func):
                # Use process pool for CPU-intensive tasks
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(
                    self.process_executor,
                    task_func,
                    *args,
                    **kwargs
                )
            else:
                # Use thread pool for I/O-bound tasks
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(
                    self.thread_executor,
                    task_func,
                    *args,
                    **kwargs
                )
            
            # Move to completed tasks
            with self._lock:
                self.completed_tasks[task_id] = {
                    'result': result,
                    'completed_at': datetime.now(),
                    'status': 'completed'
                }
                
                # Remove from active tasks
                if task_id in self.active_tasks:
                    del self.active_tasks[task_id]
            
            logger.info(f"Completed background task: {task_id}")
            return result
            
        except Exception as e:
            with self._lock:
                self.completed_tasks[task_id] = {
                    'error': str(e),
                    'completed_at': datetime.now(),
                    'status': 'failed'
                }
                
                if task_id in self.active_tasks:
                    del self.active_tasks[task_id]
            
            logger.error(f"Background task {task_id} failed: {e}")
            raise
    
    def _is_cpu_intensive(self, func: Callable) -> bool:
        """Determine if function is CPU-intensive"""
        # Simple heuristic - could be enhanced
        cpu_intensive_functions = [
            'analyze', 'optimize', 'train', 'fit', 'process',
            'calculate', 'compute', 'transform'
        ]
        
        func_name = func.__name__.lower()
        return any(pattern in func_name for pattern in cpu_intensive_functions)
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get status of background task"""
        with self._lock:
            if task_id in self.active_tasks:
                task = self.active_tasks[task_id]
                return {
                    'task_id': task_id,
                    'status': 'running',
                    'created_at': datetime.now()  # Could track actual creation time
                }
            elif task_id in self.completed_tasks:
                return {
                    'task_id': task_id,
                    **self.completed_tasks[task_id]
                }
            else:
                return None
    
    async def cancel_task(self, task_id: str) -> bool:
        """Cancel background task"""
        with self._lock:
            if task_id in self.active_tasks:
                task = self.active_tasks[task_id]
                task.cancel()
                del self.active_tasks[task_id]
                
                self.completed_tasks[task_id] = {
                    'completed_at': datetime.now(),
                    'status': 'cancelled'
                }
                
                logger.info(f"Cancelled background task: {task_id}")
                return True
        
        return False
    
    def get_active_tasks(self) -> List[str]:
        """Get list of active task IDs"""
        with self._lock:
            return list(self.active_tasks.keys())
    
    def cleanup_completed_tasks(self, max_age_hours: int = 24) -> None:
        """Clean up old completed tasks"""
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        
        with self._lock:
            completed_task_ids = list(self.completed_tasks.keys())
            for task_id in completed_task_ids:
                task_info = self.completed_tasks[task_id]
                completed_at = task_info.get('completed_at')
                
                if completed_at and completed_at < cutoff_time:
                    del self.completed_tasks[task_id]
                    logger.debug(f"Cleaned up old task: {task_id}")
    
    def shutdown(self):
        """Shutdown background processors"""
        try:
            # Cancel all active tasks
            for task_id, task in list(self.active_tasks.items()):
                task.cancel()
            
            # Shutdown executors
            self.thread_executor.shutdown(wait=True)
            self.process_executor.shutdown(wait=True)
            
            logger.info("Background processor shutdown completed")
            
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")

class PerformanceMonitor:
    """Monitor and collect performance metrics"""
    
    def __init__(self):
        self.metrics = PerformanceMetrics()
        self._cache_instances = []
        self._query_optimizer = None
        self._background_processor = None
        self._start_time = datetime.now()
        
        # Prometheus metrics
        self.request_counter = Counter('powerpy_requests_total', 'Total requests', ['endpoint', 'status'])
        self.request_duration = Histogram('powerpy_request_duration_seconds', 'Request duration', ['endpoint'])
        self.cache_hit_rate = Gauge('powerpy_cache_hit_rate', 'Cache hit rate')
        self.memory_usage = Gauge('powerpy_memory_usage_bytes', 'Memory usage in bytes')
        self.active_connections = Gauge('powerpy_active_connections', 'Active database connections')
    
    def register_cache(self, cache_instance):
        """Register cache instance for monitoring"""
        self._cache_instances.append(cache_instance)
    
    def register_query_optimizer(self, optimizer: QueryOptimizer):
        """Register query optimizer for monitoring"""
        self._query_optimizer = optimizer
    
    def register_background_processor(self, processor: BackgroundProcessor):
        """Register background processor for monitoring"""
        self._background_processor = processor
    
    def record_request(self, endpoint: str, duration: float, status: str):
        """Record API request metrics"""
        self.request_counter.labels(endpoint=endpoint, status=status).inc()
        self.request_duration.labels(endpoint=endpoint).observe(duration)
    
    def update_cache_metrics(self):
        """Update cache performance metrics"""
        if not self._cache_instances:
            return
        
        total_hits = 0
        total_requests = 0
        
        for cache in self._cache_instances:
            if hasattr(cache, 'get_stats'):
                stats = cache.get_stats()
                total_hits += stats.get('hits', 0)
                total_requests += stats.get('hits', 0) + stats.get('misses', 0)
        
        if total_requests > 0:
            hit_rate = total_hits / total_requests
            self.cache_hit_rate.set(hit_rate)
    
    def update_system_metrics(self):
        """Update system performance metrics"""
        try:
            import psutil
            process = psutil.Process()
            
            # Memory usage
            memory_info = process.memory_info()
            self.memory_usage.set(memory_info.rss)
            
            # CPU usage (simple approximation)
            cpu_percent = process.cpu_percent()
            
            # Active connections
            connections = len(process.connections())
            self.active_connections.set(connections)
            
        except ImportError:
            # psutil not available, skip system metrics
            pass
        except Exception as e:
            logger.error(f"Failed to update system metrics: {e}")
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        uptime = datetime.now() - self._start_time
        
        # Get latest cache stats
        cache_stats = []
        for cache in self._cache_instances:
            if hasattr(cache, 'get_stats'):
                cache_stats.append(cache.get_stats())
        
        # Get background processor stats
        background_stats = {}
        if self._background_processor:
            background_stats = {
                'active_tasks': self._background_processor.get_active_tasks(),
                'completed_tasks_count': len(self._background_processor.completed_tasks)
            }
        
        # Get query optimizer stats
        query_stats = {}
        if self._query_optimizer:
            query_stats = self._query_optimizer._stats
        
        return {
            'uptime_seconds': uptime.total_seconds(),
            'uptime_hours': uptime.total_seconds() / 3600,
            'cache_statistics': cache_stats,
            'background_processing': background_stats,
            'query_optimization': query_stats,
            'system_metrics': {
                'memory_usage_mb': self.metrics.memory_usage_mb,
                'cpu_usage_percent': self.metrics.cpu_usage_percent,
                'io_operations': self.metrics.io_operations,
                'active_connections': self.metrics.active_connections
            },
            'prometheus_metrics_available': True
        }

class CacheDecorator:
    """Decorator for automatic caching"""
    
    def __init__(self, cache_manager, key_generator: Optional[Callable] = None):
        self.cache_manager = cache_manager
        self.key_generator = key_generator
    
    def __call__(self, func: Callable):
        """Decorator factory"""
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            # Generate cache key
            if self.key_generator:
                cache_key = self.key_generator(func.__name__, *args, **kwargs)
            else:
                cache_key = self._default_key_generator(func.__name__, *args, **kwargs)
            
            # Try to get from cache
            result = await self.cache_manager.get(cache_key)
            if result is not None:
                logger.debug(f"Cache hit for {cache_key}")
                return result
            
            # Execute function and cache result
            logger.debug(f"Cache miss for {cache_key}")
            result = await func(*args, **kwargs)
            await self.cache_manager.set(cache_key, result)
            
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            # Generate cache key
            if self.key_generator:
                cache_key = self.key_generator(func.__name__, *args, **kwargs)
            else:
                cache_key = self._default_key_generator(func.__name__, *args, **kwargs)
            
            # Try to get from cache
            result = self.cache_manager.get(cache_key)
            if result is not None:
                logger.debug(f"Cache hit for {cache_key}")
                return result
            
            # Execute function and cache result
            logger.debug(f"Cache miss for {cache_key}")
            result = func(*args, **kwargs)
            self.cache_manager.set(cache_key, result)
            
            return result
        
        # Return appropriate wrapper based on function type
        import inspect
        if inspect.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    def _default_key_generator(self, func_name: str, *args, **kwargs) -> str:
        """Generate default cache key"""
        # Create key from function name and parameters
        key_parts = [func_name]
        
        # Add positional args
        for arg in args:
            if isinstance(arg, (str, int, float, bool)):
                key_parts.append(str(arg))
            else:
                key_parts.append(hashlib.sha256(str(arg).encode()).hexdigest()[:16])
        
        # Add keyword args (sorted for consistency)
        for k, v in sorted(kwargs.items()):
            if isinstance(v, (str, int, float, bool)):
                key_parts.append(f"{k}={v}")
            else:
                key_parts.append(f"{k}={hashlib.sha256(str(v).encode()).hexdigest()[:16]}")
        
        return ":".join(key_parts)

class PerformanceOptimizer:
    """Main performance optimization manager"""
    
    def __init__(self):
        self.caches = {}
        self.query_optimizer = QueryOptimizer(QueryOptimization())
        self.background_processor = BackgroundProcessor()
        self.monitor = PerformanceMonitor()
        self._cache_decorator = CacheDecorator(self)
    
    def create_cache(self, config: CacheConfig) -> Union[MemoryCache, RedisCache, DiskCache]:
        """Create cache based on configuration"""
        try:
            if config.level == CacheLevel.MEMORY:
                cache = MemoryCache(config)
            elif config.level == CacheLevel.REDIS:
                cache = RedisCache(config)
            elif config.level == CacheLevel.DISK:
                cache = DiskCache(config)
            else:
                raise ValueError(f"Unsupported cache level: {config.level}")
            
            self.caches[config.name] = cache
            self.monitor.register_cache(cache)
            
            logger.info(f"Created {config.level.value} cache: {config.name}")
            return cache
            
        except Exception as e:
            logger.error(f"Failed to create cache: {e}")
            raise
    
    def get_cache(self, name: str):
        """Get cache by name"""
        return self.caches.get(name)
    
    def optimize_data_processing(self, data: Any, optimization_level: str = "basic") -> Any:
        """Optimize data processing performance"""
        try:
            if optimization_level == "basic":
                return self._basic_optimization(data)
            elif optimization_level == "aggressive":
                return self._aggressive_optimization(data)
            else:
                return data
                
        except Exception as e:
            logger.error(f"Data optimization failed: {e}")
            return data
    
    def _basic_optimization(self, data: Any) -> Any:
        """Apply basic optimizations"""
        if isinstance(data, pd.DataFrame):
            # Basic DataFrame optimizations
            if not data.empty:
                # Optimize data types
                for col in data.select_dtypes(include=['int64']).columns:
                    if data[col].min() >= 0 and data[col].max() <= 255:
                        data[col] = data[col].astype('uint8')
                    elif data[col].min() >= -128 and data[col].max() <= 127:
                        data[col] = data[col].astype('int8')
                
                # Remove duplicate rows if safe to do so
                if len(data) > 1000:  # Only for larger datasets
                    data = data.drop_duplicates()
        
        return data
    
    def _aggressive_optimization(self, data: Any) -> Any:
        """Apply aggressive optimizations"""
        data = self._basic_optimization(data)
        
        if isinstance(data, pd.DataFrame):
            # More aggressive optimizations
            if not data.empty:
                # Sort by most queried columns (simplified)
                for col in data.select_dtypes(include=['object']).columns:
                    if data[col].nunique() < len(data) * 0.1:  # Categorical
                        data[col] = data[col].astype('category')
                
                # Reset index to free up memory
                data = data.reset_index(drop=True)
                
                # Optimize memory usage
                data = data.copy()  # Ensure we have our own copy
        
        return data
    
    def cache_decorator(self, cache_name: str, key_generator: Optional[Callable] = None):
        """Create caching decorator for specific cache"""
        cache = self.get_cache(cache_name)
        if not cache:
            raise ValueError(f"Cache '{cache_name}' not found")
        
        return CacheDecorator(cache, key_generator)
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get comprehensive performance metrics"""
        return self.monitor.get_performance_report()
    
    def generate_performance_report(self) -> str:
        """Generate formatted performance report"""
        report = self.get_performance_metrics()
        
        output = f"""
PowerPy Performance Report
==========================
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

System Uptime: {report['uptime_hours']:.1f} hours

Cache Performance:
"""
        
        for cache_stat in report['cache_statistics']:
            output += f"  - Hits: {cache_stat['hits']}, Misses: {cache_stat['misses']}, Hit Rate: {cache_stat['hit_rate']:.2%}\n"
        
        output += f"""
Background Processing:
  - Active Tasks: {report['background_processing'].get('active_tasks', 0)}
  - Completed Tasks: {report['background_processing'].get('completed_tasks_count', 0)}

Query Optimization:
  - Queries Optimized: {report['query_optimization'].get('queries_optimized', 0)}
  - Queries Cached: {report['query_optimization'].get('queries_cached', 0)}

System Resources:
  - Memory Usage: {report['system_metrics']['memory_usage_mb']:.1f} MB
  - CPU Usage: {report['system_metrics']['cpu_usage_percent']:.1f}%
  - Active Connections: {report['system_metrics']['active_connections']}
"""
        
        return output

# Export main classes
__all__ = [
    'PerformanceOptimizer',
    'CacheConfig',
    'QueryOptimization',
    'PerformanceMetrics',
    'MemoryCache',
    'RedisCache',
    'DiskCache',
    'QueryOptimizer',
    'BackgroundProcessor',
    'PerformanceMonitor',
    'CacheDecorator',
    'CacheLevel',
    'CacheStrategy',
    'QueryOptimizationLevel'
]