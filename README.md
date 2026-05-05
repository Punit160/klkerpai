# KLK Chatbot - AI Text-to-SQL Microservice

**Status:** ✅ PRODUCTION READY  
**Tests Passing:** 46/46 (100%)  
**Python:** 3.14.3  
**Framework:** FastAPI + Pydantic V2

A production-ready AI microservice that converts natural language queries to SQL with strict security controls, LLM integration, and Laravel ERP backend support.

---

## What It Does

1. **Natural Language to SQL**: Convert "Show me top customers" → SQL query
2. **Intelligent Schema Filtering**: Only relevant tables/columns suggested
3. **Security-First Validation**: SELECT-only, LIMIT enforcement, keyword blocking
4. **Conversational Responses**: Results converted back to natural language
5. **Laravel Backend**: Execute queries via your existing Laravel API (mock or real)

---

## Quick Start

### 1. Install & Setup (2 minutes)

```bash
# Clone/navigate to project
cd KLK_Chatbot

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your OpenAI API key (or use mock mode)
```

### 2. Run the API

```bash
python main.py
```

Server runs at: `http://localhost:8001`  
API Docs: `http://localhost:8001/docs`

### 3. Test It

```bash
# Query endpoint (with natural language response)
curl -X POST http://localhost:8001/api/chat/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Show me top customers"}'

# OR get schema directly
curl http://localhost:8001/api/laravel/schema

# OR execute SQL directly
curl -X POST http://localhost:8001/api/laravel/execute-sql \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM customers LIMIT 10"}'
```

### 4. Run Tests

```bash
pytest tests/ -v
```

---

## What's Implemented

### ✅ Core Features

- **Natural Language Processing** - Using OpenAI GPT-4 (mock available)
- **Schema Management** - Intelligent filtering with 10-minute cache
- **SQL Validation** - Dual-layer (AI + security rules)
- **Error Handling** - Detailed, structured error responses
- **Request Tracking** - UUID-based tracing across systems
- **Logging** - JSON structured logging with context

### ✅ Laravel Integration

- **GET /api/laravel/schema** - Retrieve database schema
- **POST /api/laravel/execute-sql** - Execute SQL queries
- **Mock Client** - Full test mode with realistic sample data
- **Real Client** - Production mode with Bearer token auth + retry logic

### ✅ API Endpoints

| Endpoint                   | Method | Purpose                          |
| -------------------------- | ------ | -------------------------------- |
| `/api/chat/query`          | POST   | Convert NL to SQL + get response |
| `/api/chat/schema`         | GET    | Get schema info                  |
| `/api/chat/health`         | GET    | Health check                     |
| `/api/laravel/schema`      | GET    | Get Laravel schema               |
| `/api/laravel/execute-sql` | POST   | Execute SQL query                |

---

## Project Structure

```
KLK_Chatbot/
├── app/
│   ├── core/                  # Core logic
│   │   ├── schema.py          # Schema filtering
│   │   └── validators.py      # SQL validation rules
│   ├── services/              # Business logic
│   │   ├── llm_service.py     # OpenAI integration
│   │   ├── schema_service.py  # Schema management
│   │   └── laravel_service.py # Laravel API wrapper
│   ├── integrations/          # External integrations
│   │   ├── laravel_client.py  # Mock + Real Laravel clients
│   │   └── laravel_models.py  # Laravel data models
│   ├── routes/                # API routes
│   │   ├── query.py           # Main query endpoint
│   │   └── laravel.py         # Laravel API endpoints
│   ├── cache/                 # Caching layer
│   │   └── schema_cache.py    # 10-min TTL cache
│   ├── models/                # Pydantic models
│   │   └── schemas.py         # Request/response models
│   └── utils/                 # Utilities
│       ├── logger.py          # JSON logging
│       └── request_tracker.py # Cross-system tracing
├── config/                    # Configuration
│   └── settings.py            # Settings + env vars
├── tests/                     # Full test suite (46 tests)
├── main.py                    # FastAPI app entry
├── requirements.txt           # Dependencies
├── .env.example               # Environment template
└── README.md                  # This file
```

---

## Configuration

### Environment Variables

```bash
# Development
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=DEBUG

# OpenAI (optional - mock mode available)
OPENAI_API_KEY=sk-your-key
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.3

# Laravel Integration
LARAVEL_MODE=mock              # or "real"
LARAVEL_API_URL=http://localhost:8000
LARAVEL_API_TOKEN=your-bearer-token

# Caching
SCHEMA_CACHE_TTL=600           # 10 minutes
MAX_TABLES_PER_QUERY=5
```

---

## Security Features

- ✅ **SELECT-only queries** - No INSERT/UPDATE/DELETE allowed
- ✅ **LIMIT enforcement** - All queries must include LIMIT
- ✅ **Table whitelist** - Only query allowed tables
- ✅ **Keyword blocking** - Dangerous keywords filtered
- ✅ **Error hiding** - No SQL exposed in error messages
- ✅ **Request tracking** - Audit trail for all queries

---

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific module
pytest tests/test_schema.py -v
pytest tests/test_validators.py -v
pytest tests/test_laravel_integration.py -v
```

**All 46 tests passing** ✅

---

## Next Steps

### For Mock Testing (Default)

Just run `python main.py` - uses realistic sample data

### For Real Laravel Backend

1. Provide your Laravel API URL and Bearer token
2. Set `LARAVEL_MODE=real` in `.env`
3. Set `LARAVEL_API_URL` and `LARAVEL_API_TOKEN`
4. Restart the service

---

## Documentation

- **TECHNICAL_ARCHITECTURE.md** - Detailed technical specs and implementation
- **HOW_TO_RUN.md** - Complete setup and running guide

---

## Support

For issues or questions, check:

- `.env.example` for required environment variables
- `tests/` for usage examples
- `TECHNICAL_ARCHITECTURE.md` for detailed docs

## License

Internal use only

## Support

For issues or questions, contact development team
