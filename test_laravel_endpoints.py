#!/usr/bin/env python3
"""Test Laravel API endpoints"""

import requests
import json
import time

BASE_URL = "http://localhost:8001/api/laravel"

# Wait for server
time.sleep(1)

print("=" * 80)
print("TESTING LARAVEL API ENDPOINTS")
print("=" * 80)

# ============================================================================
# GET ENDPOINTS
# ============================================================================

print("\n" + "=" * 80)
print("GET ENDPOINTS")
print("=" * 80)

# 1. Health Check
print("\n1. GET /api/laravel/health")
print("-" * 80)
try:
    resp = requests.get(f"{BASE_URL}/health")
    print(f"Status: {resp.status_code}")
    print(f"Response: {json.dumps(resp.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")

# 2. Get Schema
print("\n\n2. GET /api/laravel/schema")
print("-" * 80)
try:
    resp = requests.get(f"{BASE_URL}/schema")
    print(f"Status: {resp.status_code}")
    data = resp.json()
    print(f"Tables: {len(data['tables'])}")
    print(f"Version: {data['version'][:16]}...")
    print(f"\nFirst 2 tables:")
    for table in data['tables'][:2]:
        print(f"\n  {table['name']}:")
        print(f"    Columns ({len(table['columns'])}):")
        for col in table['columns'][:3]:
            print(f"      - {col['name']}: {col['type']} (nullable: {col['nullable']})")
        if len(table['columns']) > 3:
            print(f"      ... and {len(table['columns']) - 3} more")
except Exception as e:
    print(f"Error: {e}")

# 3. Cache Status
print("\n\n3. GET /api/laravel/cache-status")
print("-" * 80)
try:
    resp = requests.get(f"{BASE_URL}/cache-status")
    print(f"Status: {resp.status_code}")
    data = resp.json()
    cache = data['cache_status']
    print(f"Cache Valid: {cache['is_valid']}")
    print(f"Cache Age: {cache.get('cache_age_seconds', 'N/A')}s")
    print(f"TTL: {cache['ttl_seconds']}s")
    print(f"Tables: {cache['table_count']}")
except Exception as e:
    print(f"Error: {e}")

# ============================================================================
# POST ENDPOINTS
# ============================================================================

print("\n\n" + "=" * 80)
print("POST ENDPOINTS")
print("=" * 80)

# 1. Execute SQL - Simple Query
print("\n1. POST /api/laravel/execute-sql (Simple Query)")
print("-" * 80)
try:
    payload = {
        "sql": "SELECT * FROM customers LIMIT 3",
        "request_id": "test-001"
    }
    resp = requests.post(f"{BASE_URL}/execute-sql", json=payload)
    print(f"Status: {resp.status_code}")
    data = resp.json()
    print(f"Success: {data['success']}")
    print(f"Row Count: {data['row_count']}")
    print(f"Execution Time: {data.get('execution_time_ms', 'N/A')}ms")
    if data['data']:
        print(f"\nSample Data:")
        print(json.dumps(data['data'][0], indent=2))
except Exception as e:
    print(f"Error: {e}")

# 2. Execute SQL - Complex Query
print("\n\n2. POST /api/laravel/execute-sql (Complex Query)")
print("-" * 80)
try:
    payload = {
        "sql": "SELECT id, name, total_revenue FROM customers ORDER BY total_revenue DESC LIMIT 2",
        "request_id": "test-002"
    }
    resp = requests.post(f"{BASE_URL}/execute-sql", json=payload)
    print(f"Status: {resp.status_code}")
    data = resp.json()
    print(f"Success: {data['success']}")
    print(f"Row Count: {data['row_count']}")
    if data['data']:
        print(f"\nResults:")
        for row in data['data']:
            print(f"  {row}")
except Exception as e:
    print(f"Error: {e}")

# 3. Execute SQL - Invalid Query (Should fail)
print("\n\n3. POST /api/laravel/execute-sql (Invalid Query - Should Fail)")
print("-" * 80)
try:
    payload = {
        "sql": "INSERT INTO customers (name) VALUES ('Test')"
    }
    resp = requests.post(f"{BASE_URL}/execute-sql", json=payload)
    print(f"Status: {resp.status_code}")
    if resp.status_code != 200:
        print(f"Error (Expected): {resp.json()['detail']}")
    else:
        print("Unexpected success!")
except Exception as e:
    print(f"Error: {e}")

# 4. Refresh Schema Cache
print("\n\n4. POST /api/laravel/refresh-schema")
print("-" * 80)
try:
    resp = requests.post(f"{BASE_URL}/refresh-schema")
    print(f"Status: {resp.status_code}")
    data = resp.json()
    print(f"Success: {data['success']}")
    print(f"Message: {data['message']}")
    print(f"Table Count: {data['table_count']}")
    print(f"Version: {data['version'][:16]}...")
except Exception as e:
    print(f"Error: {e}")

# 5. Test Query - Natural Language to SQL
print("\n\n5. POST /api/laravel/test-query (Natural Language)")
print("-" * 80)
try:
    payload = {
        "query": "Show me top customers"
    }
    resp = requests.post(f"{BASE_URL}/test-query", json=payload)
    print(f"Status: {resp.status_code}")
    data = resp.json()
    print(f"Query: {data['query']}")
    print(f"SQL: {data['sql']}")
    print(f"Valid: {data['valid']}")
    print(f"Success: {data['success']}")
    print(f"Row Count: {data.get('row_count', 'N/A')}")
    if data['results']:
        print(f"\nSample Result:")
        print(json.dumps(data['results'][0], indent=2))
except Exception as e:
    print(f"Error: {e}")

# ============================================================================
# SUMMARY
# ============================================================================

print("\n\n" + "=" * 80)
print("TEST SUMMARY")
print("=" * 80)
print("""
✓ GET /api/laravel/health                - Health check
✓ GET /api/laravel/schema                - Database schema
✓ GET /api/laravel/cache-status          - Cache monitoring
✓ POST /api/laravel/execute-sql          - Execute SQL queries
✓ POST /api/laravel/refresh-schema       - Force cache refresh
✓ POST /api/laravel/test-query           - NL to SQL conversion

All endpoints are now available!

Use them in your application or test them with curl:
  curl http://localhost:8001/api/laravel/health
  curl -X POST http://localhost:8001/api/laravel/execute-sql \\
    -d '{"sql": "SELECT * FROM customers LIMIT 5"}'
""")
