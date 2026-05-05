"""Integration tests for Laravel service and client"""

import pytest
import asyncio
from app.integrations.laravel_client import MockLaravelClient, RealLaravelClient
from app.integrations.laravel_models import SchemaResponse, SQLExecutionResponse
from app.cache.schema_cache import SchemaCacheManager
from app.services.laravel_service import LaravelService
from app.utils.request_tracker import RequestTracker


class TestMockLaravelClient:
    """Test MockLaravelClient functionality"""
    
    @pytest.mark.asyncio
    async def test_mock_client_get_schema(self):
        """Test mock client returns valid schema"""
        client = MockLaravelClient()
        schema = await client.get_schema()
        
        assert isinstance(schema, SchemaResponse)
        assert schema.success is True
        assert len(schema.tables) > 0
        assert schema.version is not None
        
        # Check table names
        table_names = {table.name for table in schema.tables}
        expected_tables = {"customers", "orders", "products", "inventory", "sales"}
        assert table_names == expected_tables
    
    @pytest.mark.asyncio
    async def test_mock_client_execute_sql(self):
        """Test mock client returns valid SQL results"""
        client = MockLaravelClient()
        sql = "SELECT * FROM customers LIMIT 5"
        response = await client.execute_sql(sql)
        
        assert isinstance(response, SQLExecutionResponse)
        assert response.success is True
        assert response.data is not None
        assert response.row_count == len(response.data)
        assert response.execution_time_ms > 0
    
    @pytest.mark.asyncio
    async def test_mock_client_health_check(self):
        """Test mock client health check"""
        client = MockLaravelClient()
        is_healthy = await client.health_check()
        
        assert is_healthy is True
    
    @pytest.mark.asyncio
    async def test_mock_client_schema_versioning(self):
        """Test schema versioning remains consistent"""
        client = MockLaravelClient()
        schema1 = await client.get_schema()
        schema2 = await client.get_schema()
        
        assert schema1.version == schema2.version


class TestSchemaCacheManager:
    """Test schema caching functionality"""
    
    def test_cache_validity_check(self):
        """Test cache validity checking"""
        cache = SchemaCacheManager(ttl_seconds=5)
        
        # Initially invalid
        assert cache.is_cache_valid() is False
        
        # After setting, valid
        from app.integrations.laravel_models import SchemaTable
        schema = SchemaResponse(
            tables=[SchemaTable(name="test", columns=[])],
            version="v1",
            success=True
        )
        cache.set_schema(schema)
        
        assert cache.is_cache_valid() is True
    
    def test_cache_expiration(self):
        """Test cache expiration"""
        import time
        cache = SchemaCacheManager(ttl_seconds=1)
        
        from app.integrations.laravel_models import SchemaTable
        schema = SchemaResponse(
            tables=[SchemaTable(name="test", columns=[])],
            version="v1",
            success=True
        )
        cache.set_schema(schema)
        
        assert cache.is_cache_valid() is True
        
        # Wait for expiration
        time.sleep(1.1)
        assert cache.is_cache_valid() is False
    
    def test_version_validation(self):
        """Test schema version validation"""
        cache = SchemaCacheManager()
        
        # First version set
        assert cache.validate_schema_version("v1") is True
        
        # Same version
        cache.schema_version = "v1"
        assert cache.validate_schema_version("v1") is True
        
        # Different version
        assert cache.validate_schema_version("v2") is False
    
    def test_cache_invalidation(self):
        """Test manual cache invalidation"""
        cache = SchemaCacheManager()
        
        from app.integrations.laravel_models import SchemaTable
        schema = SchemaResponse(
            tables=[SchemaTable(name="test", columns=[])],
            version="v1",
            success=True
        )
        cache.set_schema(schema)
        
        assert cache.cached_schema is not None
        
        cache.invalidate()
        
        assert cache.cached_schema is None
        assert cache.is_cache_valid() is False


class TestLaravelService:
    """Test high-level Laravel service"""
    
    @pytest.mark.asyncio
    async def test_service_get_schema_cached(self):
        """Test Laravel service schema caching"""
        client = MockLaravelClient()
        cache = SchemaCacheManager(ttl_seconds=300)
        service = LaravelService(client, cache)
        
        schema = await service.get_schema_cached()
        
        assert schema.success is True
        assert len(schema.tables) > 0
        
        # Verify it was cached
        assert cache.cached_schema is not None
    
    @pytest.mark.asyncio
    async def test_service_execute_query(self):
        """Test Laravel service query execution"""
        client = MockLaravelClient()
        cache = SchemaCacheManager()
        service = LaravelService(client, cache)
        
        sql = "SELECT * FROM orders LIMIT 10"
        response = await service.execute_query(sql)
        
        assert response.success is True
        assert response.row_count >= 0
    
    @pytest.mark.asyncio
    async def test_service_with_request_tracker(self):
        """Test Laravel service with request tracking"""
        client = MockLaravelClient()
        cache = SchemaCacheManager()
        service = LaravelService(client, cache)
        
        tracker = RequestTracker()
        sql = "SELECT * FROM products LIMIT 5"
        
        response = await service.execute_query(sql, tracker=tracker)
        
        assert response.success is True
        summary = tracker.get_summary()
        assert summary["request_id"] is not None
    
    @pytest.mark.asyncio
    async def test_service_health_check(self):
        """Test service health check"""
        client = MockLaravelClient()
        cache = SchemaCacheManager()
        service = LaravelService(client, cache)
        
        is_healthy = await service.health_check()
        
        assert is_healthy is True


class TestRequestTracker:
    """Test request tracking"""
    
    def test_tracker_creation(self):
        """Test request tracker initialization"""
        tracker = RequestTracker()
        
        assert tracker.request_id is not None
        assert tracker.get_elapsed_seconds() >= 0
    
    def test_tracker_operations(self):
        """Test operation tracking"""
        import time
        tracker = RequestTracker()
        
        tracker.start_operation("test_op")
        time.sleep(0.1)
        tracker.end_operation("test_op", success=True)
        
        summary = tracker.get_summary()
        assert "test_op" in summary["operations"]
        assert summary["operations"]["test_op"]["status"] == "success"
        assert summary["operations"]["test_op"]["duration_seconds"] >= 0.1
    
    def test_tracker_error_handling(self):
        """Test error operation tracking"""
        tracker = RequestTracker()
        
        tracker.start_operation("error_op")
        tracker.end_operation("error_op", success=False, error="Test error")
        
        summary = tracker.get_summary()
        assert summary["operations"]["error_op"]["status"] == "failed"
        assert summary["operations"]["error_op"]["error"] == "Test error"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
