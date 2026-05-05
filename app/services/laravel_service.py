"""High-level Laravel service wrapper"""

from typing import Optional, List
from datetime import datetime, timezone

from app.integrations.laravel_client import LaravelClientInterface
from app.integrations.laravel_models import SchemaResponse, SQLExecutionResponse
from app.cache.schema_cache import SchemaCacheManager
from app.utils.request_tracker import RequestTracker
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LaravelService:
    """High-level service for Laravel API interactions"""
    
    def __init__(self, client: LaravelClientInterface, cache: SchemaCacheManager):
        """
        Initialize Laravel service
        
        Args:
            client: LaravelClientInterface (mock or real)
            cache: SchemaCacheManager for schema caching
        """
        self.client = client
        self.cache = cache
        logger.info(f"Initialized LaravelService with {client.name}")
    
    async def get_schema_cached(self, force_refresh: bool = False) -> SchemaResponse:
        """
        Get database schema with caching
        
        Args:
            force_refresh: Force refresh even if cache is valid
        
        Returns:
            SchemaResponse with tables and metadata
        """
        logger.info("Getting schema (cached)", extra={"force_refresh": force_refresh})
        
        # Check if we can use cached version
        if not force_refresh and self.cache.is_cache_valid():
            cached = self.cache.get_schema()
            if cached:
                return cached
        
        # Fetch fresh schema from Laravel
        logger.info("Fetching fresh schema from Laravel")
        try:
            schema = await self.client.get_schema()
            
            # Validate schema version
            self.cache.validate_schema_version(schema.version)
            
            # Cache the schema
            self.cache.set_schema(schema)
            
            logger.info(
                "Schema fetched and cached",
                extra={"table_count": len(schema.tables), "version": schema.version}
            )
            return schema
        
        except Exception as e:
            logger.error(f"Failed to fetch schema: {str(e)}")
            
            # Fall back to cached version if available
            if self.cache.cached_schema:
                logger.warning("Using outdated cached schema due to fetch error")
                return self.cache.cached_schema
            
            raise
    
    async def execute_query(
        self,
        sql: str,
        request_id: Optional[str] = None,
        tracker: Optional[RequestTracker] = None
    ) -> SQLExecutionResponse:
        """
        Execute SQL query with error handling and tracing
        
        Args:
            sql: SQL query to execute
            request_id: Request ID for tracing (auto-generated if None)
            tracker: RequestTracker for operation tracking
        
        Returns:
            SQLExecutionResponse with results or error
        """
        request_id = request_id or "auto"
        operation_name = f"execute_query_{request_id}"
        
        logger.info(
            "Executing SQL query",
            extra={"sql": sql[:50], "request_id": request_id}
        )
        
        if tracker:
            tracker.start_operation(operation_name)
        
        try:
            response = await self.client.execute_sql(sql, request_id=request_id)
            
            if tracker:
                tracker.end_operation(operation_name, success=response.success)
            
            log_level = "info" if response.success else "warning"
            log_func = logger.info if response.success else logger.warning
            
            log_func(
                "SQL query executed",
                extra={
                    "request_id": request_id,
                    "success": response.success,
                    "row_count": response.row_count,
                    "execution_time_ms": response.execution_time_ms
                }
            )
            
            return response
        
        except Exception as e:
            logger.error(f"Error executing query: {str(e)}", extra={"request_id": request_id})
            
            if tracker:
                tracker.end_operation(operation_name, success=False, error=str(e))
            
            return SQLExecutionResponse(
                success=False,
                error=str(e),
                data=None,
                row_count=0
            )
    
    async def health_check(self) -> bool:
        """Check if Laravel API is healthy"""
        logger.info("Running health check")
        try:
            is_healthy = await self.client.health_check()
            logger.info(f"Health check result: {'healthy' if is_healthy else 'unhealthy'}")
            return is_healthy
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return False
    
    def get_cache_status(self) -> dict:
        """Get cache status for monitoring"""
        return self.cache.get_cache_status()
    
    def invalidate_schema_cache(self) -> None:
        """Force invalidate schema cache"""
        self.cache.invalidate()
        logger.info("Schema cache invalidated")
