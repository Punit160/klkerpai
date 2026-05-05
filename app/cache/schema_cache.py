"""Schema caching with version tracking and automatic refresh"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import asyncio

from app.integrations.laravel_models import SchemaResponse
from app.utils.logger import get_logger

logger = get_logger(__name__)


class SchemaCacheManager:
    """Manages schema caching with versioning and automatic refresh"""
    
    def __init__(self, ttl_seconds: int = 600, refresh_threshold: int = 60):
        """
        Initialize schema cache manager
        
        Args:
            ttl_seconds: Time to live for cache (default 10 minutes)
            refresh_threshold: Attempt refresh if expires within this many seconds
        """
        self.ttl = ttl_seconds
        self.refresh_threshold = refresh_threshold
        
        self.cached_schema: Optional[SchemaResponse] = None
        self.cached_at: Optional[datetime] = None
        self.schema_version: Optional[str] = None
        self.refresh_task: Optional[asyncio.Task] = None
        
        logger.info(f"Initialized SchemaCacheManager (TTL: {ttl_seconds}s)")
    
    def is_cache_valid(self) -> bool:
        """Check if cache is still valid"""
        if not self.cached_schema or not self.cached_at:
            return False
        
        age = (datetime.now() - self.cached_at).total_seconds()
        is_valid = age < self.ttl
        
        if not is_valid:
            logger.info(f"Cache expired (age: {age:.1f}s, TTL: {self.ttl}s)")
        
        return is_valid
    
    def should_refresh(self) -> bool:
        """Check if cache should be proactively refreshed"""
        if not self.cached_at:
            return True
        
        age = (datetime.now() - self.cached_at).total_seconds()
        should = age > (self.ttl - self.refresh_threshold)
        
        if should:
            logger.info(f"Cache approaching expiration (age: {age:.1f}s, will refresh at: {self.ttl - self.refresh_threshold}s)")
        
        return should
    
    def set_schema(self, schema: SchemaResponse) -> None:
        """Cache schema response"""
        self.cached_schema = schema
        self.cached_at = datetime.now()
        self.schema_version = schema.version
        
        logger.info(
            f"Schema cached",
            extra={
                "version": schema.version,
                "table_count": len(schema.tables),
                "ttl_seconds": self.ttl
            }
        )
    
    def get_schema(self) -> Optional[SchemaResponse]:
        """Get cached schema if valid"""
        if self.is_cache_valid():
            logger.info("Using cached schema")
            return self.cached_schema
        
        logger.warning("Cache invalid or not initialized")
        return None
    
    def validate_schema_version(self, new_version: str) -> bool:
        """
        Check if schema version changed
        
        Returns True if version matches cached version (no change)
        Returns False if version differs (schema changed on server)
        """
        if not self.schema_version:
            logger.info(f"First schema fetch (version: {new_version})")
            return True
        
        if self.schema_version == new_version:
            logger.info("Schema version unchanged")
            return True
        
        logger.warning(
            f"Schema version changed",
            extra={
                "old_version": self.schema_version,
                "new_version": new_version
            }
        )
        return False
    
    def invalidate(self) -> None:
        """Force cache invalidation"""
        self.cached_schema = None
        self.cached_at = None
        logger.info("Schema cache invalidated")
    
    def get_cache_age_seconds(self) -> Optional[float]:
        """Get how many seconds since cache was updated"""
        if not self.cached_at:
            return None
        return (datetime.now() - self.cached_at).total_seconds()
    
    def get_cache_status(self) -> Dict[str, Any]:
        """Get current cache status for monitoring"""
        return {
            "is_valid": self.is_cache_valid(),
            "should_refresh": self.should_refresh(),
            "cache_age_seconds": self.get_cache_age_seconds(),
            "ttl_seconds": self.ttl,
            "schema_version": self.schema_version,
            "table_count": len(self.cached_schema.tables) if self.cached_schema else 0,
            "cached_at": self.cached_at.isoformat() if self.cached_at else None
        }


# Global cache instance
_schema_cache: Optional[SchemaCacheManager] = None


def init_schema_cache(ttl_seconds: int = 600) -> SchemaCacheManager:
    """Initialize global schema cache"""
    global _schema_cache
    _schema_cache = SchemaCacheManager(ttl_seconds=ttl_seconds)
    return _schema_cache


def get_schema_cache() -> SchemaCacheManager:
    """Get global schema cache instance"""
    global _schema_cache
    if _schema_cache is None:
        _schema_cache = SchemaCacheManager()
    return _schema_cache
