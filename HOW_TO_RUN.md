# How to Run - Complete Setup Guide

**Quick Version:** 3 minutes setup, then `python main.py`

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Running the Application](#running-the-application)
5. [Testing](#testing)
6. [Using the API](#using-the-api)
7. [Switching to Real Laravel](#switching-to-real-laravel)
8. [Common Issues](#common-issues)

---

## Prerequisites

### Required

- **Python 3.10+** (Tested on Python 3.14.3)
- **pip** (Python package manager)
- **OpenAI API Key** (optional - mock mode available without it)

### Optional

- **curl** or **Postman** for testing endpoints
- **Git** for version control
- **Docker** (if running in containers)

### Verify Python

```bash
python --version
# Output: Python 3.14.3 (or similar 3.10+)

pip --version
# Output: pip 24.x.x from ...
```

---

## Installation

### Step 1: Navigate to Project

```bash
cd c:\Users\HP\OneDrive\Documents\Projects\KLK_Chatbot
# OR your project path
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

**Verify activation** (should show `(venv)` prefix):

```bash
(venv) C:\Users\HP\...>
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**Packages installed:**

- fastapi==0.104.1
- uvicorn==0.24.0
- pydantic==2.5.0
- openai==1.3.6
- sqlparse==0.4.4
- pytest==7.4.3
- aiohttp==3.9.1
- python-json-logger==2.0.7

**Verify installation:**

```bash
pip list | grep -E "fastapi|pydantic|openai"
```

### Step 4: Setup Environment File

```bash
# Copy example to .env
cp .env.example .env

# Edit .env with your settings
# Windows: notepad .env
# macOS: nano .env
```

---

## Configuration

### For Mock Mode (Default - No API Key Needed)

Edit `.env`:

```bash
# Development settings
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=DEBUG

# Use mock - no API key needed!
OPENAI_API_KEY=sk-dummy-key-for-testing
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.3

# Laravel Mock Mode (default)
LARAVEL_MODE=mock
LARAVEL_API_URL=http://localhost:8000
LARAVEL_API_TOKEN=mock-token

# Caching
SCHEMA_CACHE_TTL=600
MAX_TABLES_PER_QUERY=5
```

### For Real Mode (With OpenAI)

Edit `.env`:

```bash
ENVIRONMENT=production
DEBUG=False
LOG_LEVEL=INFO

# Get key from https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-proj-your-real-key-here
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.3

# Same as above for Laravel
LARAVEL_MODE=mock
```

### For Real Laravel Backend

Edit `.env`:

```bash
# ... other settings ...

# Switch to real mode
LARAVEL_MODE=real
LARAVEL_API_URL=http://your-laravel-server:8000
LARAVEL_API_TOKEN=your-bearer-token-here
```

---

## Running the Application

### Method 1: Direct Python (Development)

```bash
# Make sure venv is activated
(venv) python main.py

# Output:
# INFO:     Uvicorn running on http://127.0.0.1:8001
# INFO:     Application startup complete
```

**Access:**

- API: `http://localhost:8001`
- Docs: `http://localhost:8001/docs`
- ReDoc: `http://localhost:8001/redoc`

### Method 2: Uvicorn with Auto-Reload (Development)

```bash
(venv) uvicorn main:app --reload --port 8001

# Output:
# INFO:     Uvicorn running on http://127.0.0.1:8001
# INFO:     Application startup complete
```

**Benefits:** Auto-reloads on file changes (great for development)

### Method 3: Uvicorn Production Mode

```bash
(venv) uvicorn main:app --host 0.0.0.0 --port 8001 --workers 4

# Output:
# INFO:     Started server process [12345]
# INFO:     Uvicorn running on http://0.0.0.0:8001
```

**Features:**

- Production-ready
- Multiple workers for concurrency
- All interfaces (0.0.0.0)

### Stop the Server

Press `Ctrl+C` in terminal

```bash
^C
INFO:     Shutting down
INFO:     Shutdown complete
```

---

## Testing

### Run All Tests

```bash
# Make sure venv is activated
(venv) pytest tests/ -v

# Output:
# ====== 46 passed in 3.36s ======
```

### Run Specific Tests

```bash
# Schema tests
pytest tests/test_schema.py -v

# Validation tests
pytest tests/test_validators.py -v

# Laravel integration tests
pytest tests/test_laravel_integration.py -v

# Formatting tests
pytest tests/test_formatting.py -v
```

### Run with Coverage

```bash
pytest tests/ --cov=app --cov-report=html

# Report in: htmlcov/index.html
```

### Run Single Test

```bash
pytest tests/test_schema.py::TestSchemaFilter::test_keyword_score -v
```

---

## Using the API

### Option 1: Using curl (Command Line)

**Start the server first:**

```bash
(venv) python main.py
```

**In another terminal:**

#### Test 1: Convert Natural Language to SQL

```bash
curl -X POST http://localhost:8001/api/chat/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Show me top customers"}'
```

**Response:**

```json
{
  "type": "sql",
  "sql": "SELECT * FROM customers LIMIT 100",
  "natural_language": "Found 3 records for top customers...",
  "tables_used": ["customers"],
  "confidence": 0.95,
  "execution_time_ms": 250
}
```

#### Test 2: Get Schema

```bash
curl http://localhost:8001/api/chat/schema
```

#### Test 3: Execute SQL Directly

```bash
curl -X POST http://localhost:8001/api/laravel/execute-sql \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM customers LIMIT 5"}'
```

**Response:**

```json
{
  "success": true,
  "data": [
    { "id": 1, "name": "Acme Corp", "email": "acme@example.com" },
    { "id": 2, "name": "Tech Corp", "email": "tech@example.com" }
  ],
  "row_count": 2,
  "execution_time_ms": 125,
  "error": null
}
```

#### Test 4: Get Laravel Schema

```bash
curl http://localhost:8001/api/laravel/schema
```

#### Test 5: Health Check

```bash
curl http://localhost:8001/api/chat/health
```

---

### Option 2: Using Postman

1. **Download:** [Postman](https://www.postman.com/downloads/)

2. **Create Request:**
   - Method: `POST`
   - URL: `http://localhost:8001/api/chat/query`
   - Headers: `Content-Type: application/json`
   - Body (raw):

   ```json
   {
     "query": "Show me top 10 customers"
   }
   ```

3. **Send** and view response

---

### Option 3: Using Swagger UI (Interactive)

1. Start the server: `python main.py`
2. Open browser: `http://localhost:8001/docs`
3. Click on endpoint (e.g., `POST /api/chat/query`)
4. Click "Try it out"
5. Enter JSON in text box
6. Click "Execute"

**Advantages:**

- Visual documentation
- No need for curl/Postman
- Request/response examples built-in

---

## Switching to Real Laravel

### Prerequisites

- Running Laravel backend with API endpoints:
  - `GET /api/schema` - Returns database schema
  - `POST /api/execute-sql` - Executes SQL queries
- Bearer token for authentication

### Steps

1. **Get Your Laravel URL and Token**

   From your Laravel admin:

   ```
   API URL: http://your-laravel-app.com:8000
   API Token: your-secret-bearer-token
   ```

2. **Update .env**

   ```bash
   LARAVEL_MODE=real
   LARAVEL_API_URL=http://your-laravel-app.com:8000
   LARAVEL_API_TOKEN=your-secret-bearer-token
   ```

3. **Restart the API**

   ```bash
   # Stop current server (Ctrl+C)
   # Then restart:
   (venv) python main.py
   ```

4. **Test Connection**

   ```bash
   curl http://localhost:8001/api/laravel/schema
   ```

   **If successful:** Returns your actual database schema  
   **If failed:** Check error message and Laravel token

---

## Project Structure Summary

```
KLK_Chatbot/
├── app/                      # Main application code
│   ├── core/                 # Core logic (schema, validation)
│   ├── services/             # Business logic services
│   ├── integrations/         # Laravel integration
│   ├── routes/               # API endpoints
│   ├── cache/                # Caching layer
│   ├── models/               # Data models
│   └── utils/                # Utilities (logging, tracking)
├── config/                   # Configuration
│   └── settings.py           # Settings and env vars
├── tests/                    # Test suite (46 tests)
├── main.py                   # Entry point - run this!
├── requirements.txt          # Python dependencies
├── .env.example              # Environment template
└── README.md                 # Project overview
```

---

## Common Issues

### Issue: "Module not found" error

**Problem:**

```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**

```bash
# Make sure venv is activated (shows (venv) in terminal)
(venv) pip install -r requirements.txt
```

---

### Issue: "OpenAI API key not found"

**Problem:**

```
openai.AuthenticationError: Incorrect API key provided
```

**Solutions:**

**Option A: Set API key in .env**

```bash
OPENAI_API_KEY=sk-proj-your-real-key
```

**Option B: Use mock mode** (no key needed)

```bash
# Don't set OPENAI_API_KEY, use mock instead
# Make sure LARAVEL_MODE=mock
```

---

### Issue: "Connection refused" to Laravel API

**Problem:**

```
ConnectionError: Cannot connect to Laravel API
```

**Solutions:**

1. **Check Laravel is running:**

   ```bash
   curl http://your-laravel-url:8000/api/health
   ```

2. **Verify .env settings:**

   ```bash
   echo $LARAVEL_API_URL
   echo $LARAVEL_API_TOKEN
   ```

3. **Use mock mode for testing:**
   ```bash
   LARAVEL_MODE=mock
   ```

---

### Issue: "Port 8001 already in use"

**Problem:**

```
Address already in use: ('127.0.0.1', 8001)
```

**Solutions:**

**Option A: Use different port**

```bash
(venv) python main.py --port 8002
# OR
(venv) uvicorn main:app --port 8002
```

**Option B: Kill existing process (Windows)**

```bash
netstat -ano | findstr :8001
taskkill /PID <pid> /F
```

**Option B: Kill existing process (macOS/Linux)**

```bash
lsof -i :8001
kill -9 <pid>
```

---

### Issue: "Tests failing"

**Problem:**

```
FAILED tests/test_schema.py::TestSchemaFilter::test_keyword_score
```

**Solution:**

```bash
# Make sure all dependencies are installed
(venv) pip install -r requirements.txt

# Run tests with verbose output
(venv) pytest tests/ -v

# Check specific test
(venv) pytest tests/test_schema.py::TestSchemaFilter::test_keyword_score -v
```

---

### Issue: "SSL certificate error"

**Problem:**

```
ssl.SSLError: [SSL: CERTIFICATE_VERIFY_FAILED]
```

**Solution (for development only):**

```bash
# Set environment variable to disable SSL verification
# Windows:
set PYTHONHTTPSVERIFY=0

# macOS/Linux:
export PYTHONHTTPSVERIFY=0

# Then run
python main.py
```

**Note:** Only for development/testing!

---

## Performance Tips

### 1. Reduce Response Time

```bash
# In .env
MAX_TABLES_PER_QUERY=3          # Fewer tables = faster filtering
SCHEMA_CACHE_TTL=3600           # Cache for 1 hour
```

### 2. Use Mock Mode for Development

```bash
LARAVEL_MODE=mock               # No network latency
```

### 3. Increase Uvicorn Workers (Production)

```bash
(venv) uvicorn main:app --workers 8 --port 8001
```

### 4. Monitor Performance

```bash
# Use curl to time requests
curl -w "@curl-format.txt" http://localhost:8001/api/chat/schema
```

---

## Monitoring & Logs

### View Logs (Development)

```bash
# Logs printed to console when running:
(venv) python main.py

# Look for lines like:
# {
#   "timestamp": "2026-05-04T12:00:00.123456",
#   "level": "INFO",
#   "message": "Retrieved relevant tables",
#   "table_count": 3
# }
```

### Save Logs to File

```bash
# Redirect output to file
(venv) python main.py > logs/app.log 2>&1
```

---

## Next Steps

1. ✅ **Running locally?** Great! Try the API endpoints
2. **Want to use real Laravel?** Follow [Switching to Real Laravel](#switching-to-real-laravel)
3. **Running in production?** Use Method 3 with multiple workers
4. **Need help?** Check [Common Issues](#common-issues)

---

## Quick Reference

| Task          | Command                                                                                                                     |
| ------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Start server  | `python main.py`                                                                                                            |
| Run tests     | `pytest tests/ -v`                                                                                                          |
| Activate venv | `venv\Scripts\activate`                                                                                                     |
| Install deps  | `pip install -r requirements.txt`                                                                                           |
| View API docs | `http://localhost:8001/docs`                                                                                                |
| Test schema   | `curl http://localhost:8001/api/chat/schema`                                                                                |
| Test query    | `curl -X POST http://localhost:8001/api/chat/query -H "Content-Type: application/json" -d '{"query": "Show me customers"}'` |
