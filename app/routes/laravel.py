"""Laravel API endpoints - Simplified for schema retrieval and SQL execution"""

from fastapi import APIRouter, HTTPException, status
from typing import Optional
from pydantic import BaseModel
from app.services.laravel_service import LaravelService
from app.utils.request_tracker import create_request_tracker
from app.utils.logger import get_logger
from config.settings import get_settings, get_laravel_client
from app.cache.schema_cache import init_schema_cache

logger = get_logger(__name__)

router = APIRouter(prefix="/api/laravel", tags=["laravel"])

# Global Laravel service instance
_laravel_service: LaravelService = None


async def get_laravel_service() -> LaravelService:
    """Get or create Laravel service singleton"""
    global _laravel_service
    if _laravel_service is None:
        settings = get_settings()
        client = await get_laravel_client()
        cache = init_schema_cache(ttl_seconds=settings.schema_cache_ttl)
        _laravel_service = LaravelService(client, cache)
        logger.info(f"Initialized Laravel service with {client.name}")
    return _laravel_service


class SQLExecutionRequest(BaseModel):
    """Request model for SQL execution"""
    sql: str
    request_id: Optional[str] = None


# ============================================================================
# 1. GET /api/laravel/schema
# ============================================================================

@router.get("/schema")
async def get_database_schema():
    """
    GET /api/laravel/schema
    Retrieve database schema from Laravel backend
    
    Returns:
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
            "cached_at": "2026-05-02T12:00:00"
        }
    """
    try:
        service = await get_laravel_service()
        schema = await service.get_schema_cached()
        
        logger.info(
            "Schema retrieved",
            extra={"table_count": len(schema.tables)}
        )
        
        return {
            "success": schema.success,
            "tables": [
                {
                    "name": table.name,
                    "columns": [
                        {
                            "name": col.name,
                            "type": col.type,
                            "nullable": col.nullable,
                            "default": col.default,
                            "description": col.description
                        }
                        for col in table.columns
                    ]
                }
                for table in schema.tables
            ],
            "version": schema.version,
            "cached_at": schema.cached_at.isoformat()
        }
    except Exception as e:
        logger.error(f"Failed to get schema: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch database schema"
        )


# ============================================================================
# 2. POST /api/laravel/execute-sql
# ============================================================================

@router.post("/execute-sql")
async def execute_sql(request: SQLExecutionRequest):
    """
    POST /api/laravel/execute-sql
    Execute SQL query and return results
    
    Request Body:
        {
            "sql": "SELECT * FROM customers WHERE id = 1 LIMIT 10",
            "request_id": "optional-uuid-for-tracing"
        }
    
    Returns:
        {
            "success": true,
            "data": [
                {"id": 1, "name": "Acme Corp", "email": "contact@acme.com"}
            ],
            "row_count": 1,
            "execution_time_ms": 150,
            "error": null,
            "request_id": "uuid"
        }
    """
    try:
        # Validate SQL
        if not request.sql or len(request.sql.strip()) < 5:
            raise ValueError("SQL query is too short or empty")
        
        if request.sql.upper().count("SELECT") == 0:
            raise ValueError("Only SELECT queries are allowed")
        
        tracker = create_request_tracker()
        service = await get_laravel_service()
        
        logger.info(
            "Executing SQL",
            extra={
                "request_id": request.request_id or tracker.request_id,
                "sql": request.sql[:100]
            }
        )
        
        response = await service.execute_query(
            sql=request.sql,
            request_id=request.request_id or tracker.request_id,
            tracker=tracker
        )
        
        return {
            "success": response.success,
            "data": response.data,
            "row_count": response.row_count,
            "execution_time_ms": response.execution_time_ms,
            "error": response.error,
            "request_id": tracker.request_id
        }
    
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"SQL execution failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="SQL execution failed"
        )
