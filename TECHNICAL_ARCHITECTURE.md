# Technical Architecture & Implementation

**Last Updated:** May 4, 2026  
**Status:** Production Ready  
**Tests:** 46/46 Passing ✅

---

## Table of Contents

1. [System Architecture](#system-architecture)
2. [Core Components](#core-components)
3. [API Endpoints](#api-endpoints)
4. [Laravel Integration](#laravel-integration)
5. [Configuration](#configuration)
6. [Data Models](#data-models)
7. [Error Handling](#error-handling)
8. [Performance & Caching](#performance--caching)

---

## System Architecture

### Query Processing Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER QUERY (Natural Language)                │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  1. SCHEMA FILTERING (Intelligent Table Selection)              │
│     - Keyword matching (TF-IDF)                                 │
│     - Description brave
matching                                      │
│     - Relevance scoring                                         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  2. LLM SQL GENERATION (GPT-4)                                  │
│     - Relevant schema context                                   │
│     - Query intent analysis                                     │
│     - SQL generation with safety rules                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  3. SQL VALIDATION (Dual-Layer)                                 │
│     - SQLParse validation                                       │
│     - Security rules enforcement                                │
│     - LIMIT clause verification                                 │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  4. LARAVEL API EXECUTION (Backend)                             │
│     - Bearer token authentication                               │
│     - Retry logic (2x with backoff)                             │
│     - Error handling & logging                                  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  5. RESPONSE FORMATTING (Natural Language)                      │
│     - LLM conversion of results to conversational text          │
│     - Insights extraction (top values, totals, etc)             │
│     - Structured JSON response                                  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              JSON RESPONSE (Conversation-like)                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Core Components

### 1. Schema Management (`app/core/schema.py`)

**Purpose:** Intelligent filtering of database schema

**Key Features:**

- Keyword-based table scoring (TF-IDF)
- Description matching
- Hybrid scoring (80% keyword + 20% description)
- Ambiguity detection
- Table relevance ranking

**Methods:**

```python
get_relevant_tables(query, schema, max_tables=5)
→ Returns: List of (table_name, relevance_score) tuples

detect_ambiguity(query_keywords, table_names)
→ Returns: Boolean indicating if multiple tables could match

score_tables(query_keywords, tables)
→ Returns: Dict of table_name → confidence_score

build_schema_context(table_names, schema)
→ Returns: Formatted schema string for LLM
```

### 2. SQL Validation (`app/core/validators.py`)

**Purpose:** Enforce security and correctness rules

**Validation Rules:**

- ✅ SELECT-only queries (no INSERT/UPDATE/DELETE)
- ✅ LIMIT clause mandatory
- ✅ Table whitelist enforcement
- ✅ Dangerous keyword blocking
- ✅ SQL injection prevention (via table whitelist)

**Methods:**

```python
validate_sql(sql, allowed_tables)
→ Returns: (is_valid: bool, error_message: str)

extract_table_names(sql)
→ Returns: List of table names in query

check_dangerous_keywords(sql)
→ Returns: List of detected dangerous keywords
```

### 3. LLM Integration (`app/services/llm_service.py`)

**Purpose:** Natural language to SQL conversion and response formatting

**Features:**

- GPT-4 integration via OpenAI SDK
- Mock fallback for testing
- Temperature control (0.3 for consistency)
- Request timeout: 30s
- Error handling with fallback

**Methods:**

```python
generate_sql(query, schema_context)
→ Returns: SQL query string

format_response(query, sql, results, rows_count)
→ Returns: Natural language summary

get_insights(data)
→ Returns: Dict with key insights from data
```

### 4. Laravel Integration (`app/integrations/laravel_client.py`)

**Architecture:** Factory pattern with interface-based design

**Components:**

#### LaravelClientInterface (Abstract)

```python
class LaravelClientInterface(ABC):
    async def get_schema() → SchemaResponse
    async def execute_sql(sql: str) → SQLExecutionResponse
    async def health_check() → bool
    @property
    name() → str
```

#### MockLaravelClient

- **Purpose:** Production-quality mock for testing
- **Data:** 5 realistic tables (customers, orders, products, inventory, sales)
- **Features:**
  - Real data simulation
  - Schema versioning (MD5 hash)
  - Network delay simulation (50-200ms)
  - Query result generation
  - Error simulation capabilities

#### RealLaravelClient

- **Purpose:** Production Laravel API client
- **Authentication:** Bearer token via header
- **Error Handling:**
  - 401: Authentication failure
  - 400: Bad SQL query
  - 500+: Server error
- **Retry Logic:** 2 retries with 1s exponential backoff
- **Timeout:** 10 seconds
- **Transport:** aiohttp (async)

### 5. Schema Caching (`app/cache/schema_cache.py`)

**Purpose:** Reduce Laravel API calls

**Features:**

- 10-minute TTL (configurable via `SCHEMA_CACHE_TTL`)
- Version tracking with MD5 hash
- Auto-refresh at 60s before expiration
- Manual invalidation support
- Thread-safe singleton

**Methods:**

```python
get_schema(version_check=True)
→ Returns: Cached schema or None

set_schema(schema, version)
→ Stores schema with version hash

is_valid(current_version)
→ Checks if cache is still valid

invalidate()
→ Clears cache immediately
```

### 6. Request Tracking (`app/utils/request_tracker.py`)

**Purpose:** Cross-system tracing and debugging

**Features:**

- UUID-based request IDs
- Operation timing
- Error tracking
- Request summary generation

**Usage:**

```python
tracker = create_request_tracker()
tracker.start_operation("schema_fetch")
tracker.end_operation("schema_fetch", success=True)
tracker.add_error("validation_error", "LIMIT clause missing")
summary = tracker.summary()
```

### 7. High-Level Service (`app/services/laravel_service.py`)

**Purpose:** Unified interface for Laravel operations

**Methods:**

```python
async get_schema_cached(force_refresh=False)
→ Returns: SchemaResponse with caching

async execute_query(sql, request_id, tracker)
→ Returns: SQLExecutionResponse with timing

async health_check()
→ Returns: Boolean health status

invalidate_schema_cache()
→ Clears schema cache

get_cache_status()
→ Returns: Cache metadata (age, TTL, validity)
```

---

## API Endpoints

### Main Query Endpoint

#### POST `/api/chat/query`

**Purpose:** Convert natural language to SQL and get response

**Request:**

```json
{
  "query": "Show me top 10 customers by revenue",
  "user_id": "optional_user_123",
  "session_id": "optional_sess_456"
}
```

**Response (Success):**

```json
{
  "type": "sql",
  "sql": "SELECT customer_name, SUM(amount) FROM orders GROUP BY customer_name ORDER BY SUM(amount) DESC LIMIT 10",
  "tables_used": ["orders"],
  "confidence": 0.95,
  "natural_language": "Found 10 customers ordered by revenue:\n\n1. Acme Corp - $125,000\n2. Tech Solutions - $98,500\n...",
  "execution_time_ms": 250,
  "insights": {
    "total_revenue": 1234567,
    "top_customers": ["Acme Corp", "Tech Solutions"],
    "row_count": 10
  }
}
```

**Response (Ambiguity):**

```json
{
  "type": "ambiguity",
  "message": "Multiple tables could match this query. Please select:",
  "options": ["orders", "online_orders"],
  "query": "Show me orders"
}
```

**Response (Error):**

```json
{
  "type": "error",
  "error_code": "VALIDATION_ERROR",
  "message": "Query must include LIMIT clause",
  "query": "Show me all customers"
}
```

---

### Schema Endpoint

#### GET `/api/chat/schema`

**Purpose:** Get available schema information

**Response:**

```json
{
  "success": true,
  "tables": [
    {
      "name": "customers",
      "columns": [
        {
          "name": "id",
          "type": "integer",
          "nullable": false,
          "description": "Primary key"
        }
      ]
    }
  ],
  "total_tables": 5,
  "version": "hash"
}
```

---

### Laravel Endpoints

#### GET `/api/laravel/schema`

**Purpose:** Retrieve database schema from Laravel backend

**Response:**

```json
{
  "success": true,
  "tables": [
    {
      "name": "customers",
      "columns": [
        {
          "name": "id",
          "type": "integer",
          "nullable": false,
          "default": null,
          "description": "Primary key"
        }
      ]
    }
  ],
  "version": "5dc42d0220b09d9f4af6d7ee44cfbb7b",
  "cached_at": "2026-05-04T12:00:00"
}
```

---

#### POST `/api/laravel/execute-sql`

**Purpose:** Execute SQL query directly

**Request:**

```json
{
  "sql": "SELECT * FROM customers LIMIT 10",
  "request_id": "optional-uuid"
}
```

**Response:**

```json
{
  "success": true,
  "data": [{ "id": 1, "name": "Acme Corp", "email": "contact@acme.com" }],
  "row_count": 1,
  "execution_time_ms": 150,
  "error": null,
  "request_id": "uuid"
}
```

---

## Laravel Integration

### Connection Modes

#### Mock Mode (Default)

- **Use Case:** Development, testing, CI/CD
- **Configuration:** `LARAVEL_MODE=mock`
- **Data:** Realistic sample data with 5 tables
- **Schema Version:** MD5 hash for consistency
- **Network:** Simulated 50-200ms delay

#### Real Mode (Production)

- **Use Case:** Live Laravel backend
- **Configuration:** `LARAVEL_MODE=real`
- **Environment Variables:**
  ```
  LARAVEL_API_URL=http://your-laravel:8000
  LARAVEL_API_TOKEN=Bearer_token_here
  ```
- **Features:**
  - Bearer token authentication
  - 2x retry with exponential backoff
  - Error classification (401/400/500+)
  - 10-second timeout
  - Async/await with aiohttp

### Factory Pattern

```python
# In config/settings.py
async def get_laravel_client() -> LaravelClientInterface:
    settings = get_settings()

    if settings.laravel_mode == "mock":
        return MockLaravelClient()
    else:
        return RealLaravelClient(
            base_url=settings.laravel_api_url,
            token=settings.laravel_api_token
        )
```

---

## Configuration

### Environment Variables

```bash
# Application
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=DEBUG

# OpenAI Integration
OPENAI_API_KEY=sk-your-key          # Required for LLM
OPENAI_MODEL=gpt-4                  # Default: gpt-4
OPENAI_TEMPERATURE=0.3              # Range: 0-1 (lower = more deterministic)

# Laravel Integration
LARAVEL_MODE=mock                   # Options: "mock" or "real"
LARAVEL_API_URL=http://localhost:8000
LARAVEL_API_TOKEN=your-bearer-token

# Caching
SCHEMA_CACHE_TTL=600                # Seconds (10 minutes default)
MAX_TABLES_PER_QUERY=5              # Max relevant tables to consider
```

### Settings Structure (config/settings.py)

```python
class Settings(BaseSettings):
    # Environment
    environment: str
    debug: bool
    log_level: str

    # OpenAI
    openai_api_key: str
    openai_model: str
    openai_temperature: float

    # Laravel
    laravel_mode: LaravelMode
    laravel_api_url: str
    laravel_api_token: str

    # Caching
    schema_cache_ttl: int
    max_tables_per_query: int

    class Config:
        env_file = ".env"
        case_sensitive = False
```

---

## Data Models

### Request Models (Pydantic V2)

```python
class QueryRequest(BaseModel):
    query: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None

class SQLExecutionRequest(BaseModel):
    sql: str
    request_id: Optional[str] = None
```

### Response Models

```python
class SQLResponse(BaseModel):
    type: ResponseType  # "sql", "ambiguity", "error"
    sql: str
    natural_language: Optional[str]
    tables_used: List[str]
    confidence: float
    execution_time_ms: int
    error: Optional[str]
    insights: Optional[Dict[str, Any]]

class SchemaResponse(BaseModel):
    success: bool
    tables: List[SchemaTable]
    version: str
    cached_at: datetime

class SQLExecutionResponse(BaseModel):
    success: bool
    data: List[Dict[str, Any]]
    row_count: int
    execution_time_ms: int
    error: Optional[str]
```

---

## Error Handling

### Validation Errors

```python
# LIMIT clause missing
{
  "type": "error",
  "error_code": "VALIDATION_ERROR",
  "message": "Query must include LIMIT clause"
}

# Dangerous keyword detected
{
  "type": "error",
  "error_code": "SECURITY_ERROR",
  "message": "Query contains dangerous keyword: DELETE"
}

# Unknown table
{
  "type": "error",
  "error_code": "TABLE_ERROR",
  "message": "Table 'unknown' not in allowed tables"
}
```

### Laravel API Errors

**401 Unauthorized:**

- Cause: Invalid or missing Bearer token
- Action: Verify `LARAVEL_API_TOKEN`

**400 Bad Request:**

- Cause: Invalid SQL query format
- Action: Check query syntax

**500+ Server Error:**

- Cause: Laravel backend issue
- Action: Check Laravel logs, retry occurs automatically (2x)

### Retry Strategy

```python
# For RealLaravelClient
async def _request_with_retry(self, method, url, **kwargs):
    for attempt in range(3):  # Try 3 times (original + 2 retries)
        try:
            return await self.session.request(method, url, **kwargs)
        except asyncio.TimeoutError:
            if attempt < 2:
                await asyncio.sleep(1 * (2 ** attempt))  # Backoff
            else:
                raise
```

---

## Performance & Caching

### Schema Caching Strategy

1. **First Request:**
   - Fetch schema from Laravel API
   - Store with MD5 version hash
   - Set 10-minute TTL

2. **Subsequent Requests (within TTL):**
   - Return cached schema
   - No API call
   - Check version hash

3. **Before Expiration:**
   - At 60 seconds before TTL, auto-refresh
   - Prevents stale data

4. **Manual Refresh:**
   - Call `POST /api/laravel/refresh-schema` (if kept)
   - Or set `LARAVEL_MODE=real` with updated schema

### Execution Times

**Typical Response Times:**

| Component                 | Time            |
| ------------------------- | --------------- |
| Schema filtering          | 5-10ms          |
| LLM SQL generation        | 500-1500ms      |
| SQL validation            | 2-5ms           |
| Laravel API call (cached) | 50-100ms        |
| Response formatting       | 100-300ms       |
| **Total**                 | **~700-2000ms** |

### Optimization Tips

1. **Reduce table count:** Use `MAX_TABLES_PER_QUERY=3`
2. **Cache aggressive:** Increase `SCHEMA_CACHE_TTL` if schema rarely changes
3. **Mock mode:** Use for development (0 network latency)
4. **Batch queries:** Group related queries together
5. **Limit results:** Always use reasonable LIMIT values

---

## Testing

### Test Structure (46 tests)

```
tests/
├── test_schema.py              # Schema filtering (8 tests)
├── test_validators.py          # SQL validation (6 tests)
├── test_formatting.py          # Response formatting (11 tests)
├── test_integration.py         # API endpoints (8 tests)
└── test_laravel_integration.py # Laravel client (13 tests)
```

### Test Coverage

- ✅ Schema filtering logic
- ✅ SQL validation rules
- ✅ Mock Laravel client behavior
- ✅ Real Laravel client (mocked HTTP)
- ✅ Schema caching with TTL
- ✅ Request tracking
- ✅ API endpoint integration
- ✅ Error handling scenarios

### Running Tests

```bash
# All tests
pytest tests/ -v

# Specific module
pytest tests/test_schema.py -v

# With coverage
pytest tests/ --cov=app --cov-report=html
```

---

## Troubleshooting

### Issue: "OpenAI API key not found"

**Solution:** Set `OPENAI_API_KEY` in `.env` or use mock mode (no key required)

### Issue: "Laravel API connection failed"

**Solution:**

1. Verify `LARAVEL_API_URL` is correct
2. Check Bearer token in `LARAVEL_API_TOKEN`
3. Ensure Laravel API is running
4. Use mock mode for testing (`LARAVEL_MODE=mock`)

### Issue: "Query must include LIMIT clause"

**Solution:** All SELECT queries require LIMIT for safety. Add `LIMIT 100` to query.

### Issue: "Table not found"

**Solution:** Check schema with `GET /api/chat/schema` to see available tables

### Issue: "Request timeout"

**Solution:**

1. Reduce `MAX_TABLES_PER_QUERY` to speed up schema filtering
2. Check Laravel API performance
3. Increase `LARAVEL_API_TIMEOUT` if needed (default: 10s)

---

## Next Steps & Future Improvements

- [ ] Rate limiting per user/session
- [ ] Query result caching
- [ ] Cost tracking (OpenAI tokens)
- [ ] Audit logging to database
- [ ] Advanced error recovery
- [ ] Query optimization suggestions
- [ ] Docker/Kubernetes deployment
- [ ] Monitoring with Prometheus/Grafana
