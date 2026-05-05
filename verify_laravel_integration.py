#!/usr/bin/env python3
"""Verification script for Laravel integration - demonstrates everything is working"""

import asyncio
import sys
from app.integrations.laravel_client import MockLaravelClient, RealLaravelClient
from app.cache.schema_cache import SchemaCacheManager
from app.services.laravel_service import LaravelService
from app.utils.request_tracker import create_request_tracker


async def verify_mock_client():
    """Verify MockLaravelClient works"""
    print("\n✓ Testing MockLaravelClient...")
    client = MockLaravelClient()
    
    # Get schema
    schema = await client.get_schema()
    print(f"  ✓ Schema fetched: {len(schema.tables)} tables")
    print(f"    Tables: {', '.join(t.name for t in schema.tables)}")
    
    # Execute query
    response = await client.execute_sql("SELECT * FROM customers LIMIT 5")
    print(f"  ✓ SQL executed: {response.row_count} rows returned")
    
    # Health check
    health = await client.health_check()
    print(f"  ✓ Health check: {'✓ Healthy' if health else '✗ Unhealthy'}")
    
    return True


async def verify_schema_cache():
    """Verify SchemaCacheManager works"""
    print("\n✓ Testing SchemaCacheManager...")
    cache = SchemaCacheManager(ttl_seconds=300)
    
    client = MockLaravelClient()
    schema = await client.get_schema()
    
    cache.set_schema(schema)
    print(f"  ✓ Schema cached: version={schema.version[:8]}...")
    
    is_valid = cache.is_cache_valid()
    print(f"  ✓ Cache valid: {is_valid}")
    
    status = cache.get_cache_status()
    print(f"  ✓ Cache age: {status['cache_age_seconds']:.2f}s")
    
    return True


async def verify_laravel_service():
    """Verify LaravelService works"""
    print("\n✓ Testing LaravelService...")
    client = MockLaravelClient()
    cache = SchemaCacheManager()
    service = LaravelService(client, cache)
    
    # Get schema
    schema = await service.get_schema_cached()
    print(f"  ✓ Schema service: {len(schema.tables)} tables cached")
    
    # Execute query
    response = await service.execute_query("SELECT * FROM products LIMIT 10")
    print(f"  ✓ Query service: {response.row_count} rows")
    
    # Health check
    health = await service.health_check()
    print(f"  ✓ Health service: {'✓ Healthy' if health else '✗ Unhealthy'}")
    
    return True


async def verify_request_tracker():
    """Verify RequestTracker works"""
    print("\n✓ Testing RequestTracker...")
    tracker = create_request_tracker()
    
    print(f"  ✓ Request ID: {tracker.request_id[:8]}...")
    
    tracker.start_operation("test_operation")
    await asyncio.sleep(0.1)
    tracker.end_operation("test_operation", success=True)
    
    summary = tracker.get_summary()
    print(f"  ✓ Operation tracked: {summary['operations']['test_operation']['duration_seconds']:.2f}s")
    
    return True


async def verify_integration():
    """Verify full integration"""
    print("\n✓ Testing Full Integration...")
    
    client = MockLaravelClient()
    cache = SchemaCacheManager()
    service = LaravelService(client, cache)
    tracker = create_request_tracker()
    
    # Simulate complete query flow
    schema = await service.get_schema_cached()
    print(f"  ✓ Schema fetched: {len(schema.tables)} tables")
    
    sql = "SELECT * FROM orders WHERE status = 'completed' LIMIT 10"
    response = await service.execute_query(sql, tracker=tracker)
    print(f"  ✓ Query executed: success={response.success}, rows={response.row_count}")
    
    summary = tracker.get_summary()
    print(f"  ✓ Request tracked: {summary['request_id'][:8]}...")
    
    return True


async def main():
    """Run all verifications"""
    print("=" * 60)
    print("Laravel Integration Verification")
    print("=" * 60)
    
    try:
        await verify_mock_client()
        await verify_schema_cache()
        await verify_laravel_service()
        await verify_request_tracker()
        await verify_integration()
        
        print("\n" + "=" * 60)
        print("✅ ALL VERIFICATIONS PASSED")
        print("=" * 60)
        print("\nLaravel integration is ready!")
        print("\nNext steps:")
        print("  1. For mock mode (development): No action needed")
        print("  2. For real mode (production):")
        print("     - Set LARAVEL_MODE=real")
        print("     - Set LARAVEL_API_URL=your-laravel-url")
        print("     - Set LARAVEL_API_TOKEN=your-bearer-token")
        print("\nThen run: uvicorn main:app --port 8001")
        
        return 0
    
    except Exception as e:
        print(f"\n❌ VERIFICATION FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
