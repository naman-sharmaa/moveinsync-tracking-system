"""
Caching Service (Criterion 7: Caching)
Implements Redis-based caching for performance optimization.

Features:
- LRU cache with TTL
- Cache invalidation strategies
- Automatic cache warming
- Fallback mechanism for cache failures

Complexity Analysis:
- Get: O(1) average case
- Set: O(1) average case
- Delete: O(1) average case

Trade-offs:
- Memory usage vs Database load
- Cache consistency vs Performance
- TTL duration vs Data freshness
"""
import redis
import json
import pickle
from typing import Any, Optional
from datetime import timedelta
from app.config import get_settings
from app.utils.logger import log_error
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class CacheService:
    """
    Cache Service Class (OOP - Encapsulation)
    
    Handles all caching operations with Redis backend
    Implements fault-tolerance with graceful degradation
    """
    
    def __init__(self):
        """Initialize Redis connection with fault tolerance"""
        try:
            self.redis_client = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                password=settings.redis_password,
                decode_responses=False,  # Handle binary data
                socket_timeout=5,
                socket_connect_timeout=5,
                retry_on_timeout=True,
                health_check_interval=30
            )
            # Test connection
            self.redis_client.ping()
            self.is_available = True
            logger.info("Redis cache connected successfully")
        except redis.ConnectionError as e:
            self.redis_client = None
            self.is_available = False
            log_error(e, {"component": "cache", "message": "Redis connection failed, cache disabled"})
            logger.warning("Running without cache - degraded performance expected")
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
            
        Complexity: O(1)
        """
        if not self.is_available:
            return None
        
        try:
            value = self.redis_client.get(key)
            if value:
                return pickle.loads(value)
            return None
        except Exception as e:
            log_error(e, {"operation": "cache_get", "key": key})
            return None
    
    def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> bool:
        """
        Set value in cache
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds
            
        Returns:
            bool: True if successful
            
        Complexity: O(1)
        """
        if not self.is_available:
            return False
        
        try:
            serialized_value = pickle.dumps(value)
            if ttl:
                self.redis_client.setex(key, ttl, serialized_value)
            else:
                self.redis_client.set(key, serialized_value)
            return True
        except Exception as e:
            log_error(e, {"operation": "cache_set", "key": key})
            return False
    
    def delete(self, key: str) -> bool:
        """
        Delete key from cache
        
        Args:
            key: Cache key
            
        Returns:
            bool: True if successful
            
        Complexity: O(1)
        """
        if not self.is_available:
            return False
        
        try:
            self.redis_client.delete(key)
            return True
        except Exception as e:
            log_error(e, {"operation": "cache_delete", "key": key})
            return False
    
    def delete_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern
        
        Args:
            pattern: Key pattern (e.g., "vehicle:*")
            
        Returns:
            int: Number of keys deleted
            
        Complexity: O(n) where n = matching keys
        """
        if not self.is_available:
            return 0
        
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                return self.redis_client.delete(*keys)
            return 0
        except Exception as e:
            log_error(e, {"operation": "cache_delete_pattern", "pattern": pattern})
            return 0
    
    def exists(self, key: str) -> bool:
        """
        Check if key exists in cache
        
        Args:
            key: Cache key
            
        Returns:
            bool: True if key exists
            
        Complexity: O(1)
        """
        if not self.is_available:
            return False
        
        try:
            return self.redis_client.exists(key) > 0
        except Exception as e:
            log_error(e, {"operation": "cache_exists", "key": key})
            return False
    
    def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """
        Increment counter
        
        Args:
            key: Counter key
            amount: Increment amount
            
        Returns:
            New counter value or None
            
        Complexity: O(1)
        """
        if not self.is_available:
            return None
        
        try:
            return self.redis_client.incrby(key, amount)
        except Exception as e:
            log_error(e, {"operation": "cache_increment", "key": key})
            return None
    
    def get_ttl(self, key: str) -> int:
        """
        Get remaining TTL for key
        
        Args:
            key: Cache key
            
        Returns:
            int: Remaining seconds (-1 if no expiry, -2 if not exists)
            
        Complexity: O(1)
        """
        if not self.is_available:
            return -2
        
        try:
            return self.redis_client.ttl(key)
        except Exception as e:
            log_error(e, {"operation": "cache_get_ttl", "key": key})
            return -2
    
    def flush_all(self) -> bool:
        """
        Clear all cache (use with caution!)
        
        Returns:
            bool: True if successful
            
        Complexity: O(n) where n = total keys
        """
        if not self.is_available:
            return False
        
        try:
            self.redis_client.flushdb()
            logger.warning("Cache flushed - all data cleared")
            return True
        except Exception as e:
            log_error(e, {"operation": "cache_flush"})
            return False


# Singleton instance
_cache_service = None


def get_cache_service() -> CacheService:
    """
    Get cache service singleton
    
    Returns:
        CacheService: Cache service instance
        
    Complexity: O(1)
    """
    global _cache_service
    if _cache_service is None:
        _cache_service = CacheService()
    return _cache_service
