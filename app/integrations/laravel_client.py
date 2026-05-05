"""Laravel API client - Abstract interface, mock, and real implementations"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from datetime import datetime
import asyncio
import hashlib
import json

from app.integrations.laravel_models import (
    SchemaResponse, SchemaTable, SchemaColumn,
    SQLExecutionRequest, SQLExecutionResponse,
    LaravelHealthResponse
)
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LaravelClientInterface(ABC):
    """Abstract interface for Laravel API communication"""
    
    @abstractmethod
    async def get_schema(self) -> SchemaResponse:
        """Fetch database schema from Laravel"""
        pass
    
    @abstractmethod
    async def execute_sql(self, sql: str, request_id: Optional[str] = None) -> SQLExecutionResponse:
        """Execute SQL query on Laravel database"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check if Laravel API is healthy"""
        pass


class MockLaravelClient(LaravelClientInterface):
    """Mock Laravel client for testing - returns realistic data"""
    
    def __init__(self):
        self.name = "MockLaravelClient"
        logger.info("Initialized MockLaravelClient (testing mode)")
        self._init_mock_data()
    
    def _init_mock_data(self):
        """Initialize realistic mock data"""
        self.mock_schema = {
            "customers": [
                SchemaColumn(name="id", type="integer", nullable=False),
                SchemaColumn(name="name", type="string", nullable=False),
                SchemaColumn(name="email", type="string", nullable=False),
                SchemaColumn(name="phone", type="string", nullable=True),
                SchemaColumn(name="total_revenue", type="decimal", nullable=False),
                SchemaColumn(name="created_at", type="datetime", nullable=False),
                SchemaColumn(name="status", type="string", nullable=False),
            ],
            "orders": [
                SchemaColumn(name="id", type="integer", nullable=False),
                SchemaColumn(name="customer_id", type="integer", nullable=False),
                SchemaColumn(name="amount", type="decimal", nullable=False),
                SchemaColumn(name="status", type="string", nullable=False),
                SchemaColumn(name="date", type="date", nullable=False),
                SchemaColumn(name="notes", type="text", nullable=True),
            ],
            "products": [
                SchemaColumn(name="id", type="integer", nullable=False),
                SchemaColumn(name="name", type="string", nullable=False),
                SchemaColumn(name="sku", type="string", nullable=False),
                SchemaColumn(name="category", type="string", nullable=False),
                SchemaColumn(name="price", type="decimal", nullable=False),
                SchemaColumn(name="stock", type="integer", nullable=False),
            ],
            "inventory": [
                SchemaColumn(name="id", type="integer", nullable=False),
                SchemaColumn(name="product_id", type="integer", nullable=False),
                SchemaColumn(name="quantity", type="integer", nullable=False),
                SchemaColumn(name="warehouse", type="string", nullable=False),
                SchemaColumn(name="last_updated", type="datetime", nullable=False),
            ],
            "sales": [
                SchemaColumn(name="date", type="date", nullable=False),
                SchemaColumn(name="product_id", type="integer", nullable=False),
                SchemaColumn(name="quantity", type="integer", nullable=False),
                SchemaColumn(name="revenue", type="decimal", nullable=False),
            ],
        }
        
        self.mock_results = {
            "customers": [
                {"id": 1, "name": "Acme Corp", "email": "contact@acme.com", "total_revenue": 125000, "status": "active"},
                {"id": 2, "name": "Tech Solutions", "email": "sales@tech.com", "total_revenue": 98500, "status": "active"},
                {"id": 3, "name": "Global Industries", "email": "info@global.com", "total_revenue": 87200, "status": "active"},
                {"id": 4, "name": "Innovation Labs", "email": "hello@innovationlabs.com", "total_revenue": 65000, "status": "active"},
                {"id": 5, "name": "Startup Inc", "email": "business@startupinc.com", "total_revenue": 45000, "status": "inactive"},
            ],
            "orders": [
                {"id": 101, "customer_id": 1, "amount": 5000, "status": "completed", "date": "2026-05-01"},
                {"id": 102, "customer_id": 2, "amount": 8500, "status": "pending", "date": "2026-05-02"},
                {"id": 103, "customer_id": 1, "amount": 12500, "status": "completed", "date": "2026-05-02"},
                {"id": 104, "customer_id": 3, "amount": 3200, "status": "shipped", "date": "2026-05-01"},
                {"id": 105, "customer_id": 2, "amount": 6700, "status": "completed", "date": "2026-04-30"},
            ],
            "products": [
                {"id": 1, "name": "Widget A", "sku": "WGT-001", "category": "Tools", "price": 99.99, "stock": 150},
                {"id": 2, "name": "Widget B", "sku": "WGT-002", "category": "Tools", "price": 149.99, "stock": 85},
                {"id": 3, "name": "Gadget X", "sku": "GAD-001", "category": "Electronics", "price": 299.99, "stock": 42},
                {"id": 4, "name": "Service Plan", "sku": "SRV-001", "category": "Services", "price": 1500.00, "stock": 999},
            ],
        }
    
    async def get_schema(self) -> SchemaResponse:
        """Return mock schema"""
        logger.info("MockLaravelClient.get_schema() called")
        
        # Simulate network delay
        await asyncio.sleep(0.1)
        
        tables = [
            SchemaTable(name=name, columns=cols)
            for name, cols in self.mock_schema.items()
        ]
        
        # Create schema version hash
        schema_str = json.dumps([t.model_dump() for t in tables], sort_keys=True)
        version = hashlib.md5(schema_str.encode()).hexdigest()
        
        return SchemaResponse(
            tables=tables,
            version=version,
            cached_at=datetime.now(),
            success=True
        )
    
    async def execute_sql(self, sql: str, request_id: Optional[str] = None) -> SQLExecutionResponse:
        """Return mock results based on SQL query"""
        logger.info(f"MockLaravelClient.execute_sql() called", extra={"sql": sql[:50], "request_id": request_id})
        
        # Simulate network delay
        await asyncio.sleep(0.2)
        
        # Extract table name from SQL (simple heuristic)
        sql_upper = sql.upper()
        table_name = None
        
        for table in self.mock_schema.keys():
            if f"FROM {table.upper()}" in sql_upper or f"FROM {table}" in sql_upper:
                table_name = table
                break
        
        # Return appropriate mock data
        if table_name and table_name in self.mock_results:
            results = self.mock_results[table_name]
        else:
            results = []
        
        return SQLExecutionResponse(
            success=True,
            data=results,
            error=None,
            row_count=len(results),
            execution_time_ms=150,
            total_rows=len(results),
            has_more=False
        )
    
    async def health_check(self) -> bool:
        """Return mock health status"""
        logger.info("MockLaravelClient.health_check() called")
        await asyncio.sleep(0.05)
        return True


class RealLaravelClient(LaravelClientInterface):
    """Real Laravel API client for production"""
    
    def __init__(self, base_url: str, api_token: str):
        self.base_url = base_url.rstrip("/")
        self.api_token = api_token
        self.name = "RealLaravelClient"
        self.max_retries = 2
        self.retry_delay = 1  # seconds
        
        logger.info(f"Initialized RealLaravelClient", extra={"base_url": self.base_url})
    
    def _get_headers(self) -> Dict[str, str]:
        """Build authorization headers"""
        return {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    async def get_schema(self) -> SchemaResponse:
        """Fetch schema from Laravel API"""
        try:
            import aiohttp
            
            url = f"{self.base_url}/api/schema"
            logger.info(f"Fetching schema from {url}")
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self._get_headers(), timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        logger.info("Schema fetched successfully")
                        return SchemaResponse(**data)
                    elif response.status == 401:
                        logger.error("Unauthorized - invalid API token")
                        raise Exception("Unauthorized: Invalid API token")
                    else:
                        raise Exception(f"HTTP {response.status}")
        
        except Exception as e:
            logger.error(f"Failed to fetch schema: {str(e)}")
            raise
    
    async def execute_sql(self, sql: str, request_id: Optional[str] = None) -> SQLExecutionResponse:
        """Execute SQL on Laravel database with retry logic"""
        
        for attempt in range(self.max_retries + 1):
            try:
                import aiohttp
                
                url = f"{self.base_url}/api/execute-sql"
                payload = {
                    "sql": sql,
                    "request_id": request_id
                }
                
                logger.info(
                    f"Executing SQL (attempt {attempt + 1}/{self.max_retries + 1})",
                    extra={"sql": sql[:50], "request_id": request_id}
                )
                
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        url,
                        json=payload,
                        headers=self._get_headers(),
                        timeout=10
                    ) as response:
                        if response.status == 200:
                            data = await response.json()
                            logger.info("SQL executed successfully")
                            return SQLExecutionResponse(**data)
                        
                        elif response.status == 401:
                            logger.error("Unauthorized - token may have expired")
                            raise Exception("Unauthorized")
                        
                        elif response.status == 400:
                            # Bad request - likely SQL syntax error
                            error_data = await response.json()
                            logger.error(f"Bad request: {error_data}")
                            return SQLExecutionResponse(
                                success=False,
                                error=error_data.get("message", "Invalid SQL"),
                                data=None
                            )
                        
                        elif response.status >= 500:
                            # Server error - retry
                            if attempt < self.max_retries:
                                logger.warning(f"Server error, retrying in {self.retry_delay}s...")
                                await asyncio.sleep(self.retry_delay)
                                continue
                            raise Exception(f"Server error: HTTP {response.status}")
                        
                        else:
                            raise Exception(f"HTTP {response.status}")
            
            except asyncio.TimeoutError:
                logger.error("Request timeout")
                if attempt < self.max_retries:
                    logger.warning(f"Timeout, retrying in {self.retry_delay}s...")
                    await asyncio.sleep(self.retry_delay)
                    continue
                raise
            
            except Exception as e:
                logger.error(f"Error executing SQL: {str(e)}")
                if attempt < self.max_retries:
                    logger.warning(f"Retrying in {self.retry_delay}s...")
                    await asyncio.sleep(self.retry_delay)
                    continue
                raise
        
        return SQLExecutionResponse(
            success=False,
            error="Failed after retries",
            data=None
        )
    
    async def health_check(self) -> bool:
        """Check if Laravel API is healthy"""
        try:
            import aiohttp
            
            url = f"{self.base_url}/api/health"
            logger.info(f"Health check: {url}")
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self._get_headers(), timeout=5) as response:
                    return response.status == 200
        
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return False
