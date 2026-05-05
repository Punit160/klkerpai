"""Pydantic models for Laravel API communication"""

from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any, Optional
from datetime import datetime


class SchemaColumn(BaseModel):
    """Database column information"""
    name: str
    type: str
    nullable: bool = False
    default: Optional[str] = None
    description: Optional[str] = None


class SchemaTable(BaseModel):
    """Database table information"""
    name: str
    columns: List[SchemaColumn]
    description: Optional[str] = None


class SchemaResponse(BaseModel):
    """Response from Laravel GET /api/schema"""
    model_config = ConfigDict(from_attributes=True)
    
    tables: List[SchemaTable]
    version: str = Field(..., description="Schema version hash for cache validation")
    cached_at: Optional[datetime] = None
    success: bool = True


class SQLExecutionRequest(BaseModel):
    """Request to Laravel POST /api/execute-sql"""
    sql: str = Field(..., description="SQL query to execute")
    request_id: Optional[str] = Field(None, description="Request tracking ID")
    timeout_seconds: int = Field(10, description="Query timeout")


class SQLExecutionResponse(BaseModel):
    """Response from Laravel POST /api/execute-sql"""
    model_config = ConfigDict(from_attributes=True)
    
    success: bool
    data: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None
    row_count: int = 0
    execution_time_ms: int = 0
    total_rows: Optional[int] = None
    has_more: bool = False
    next_page_token: Optional[str] = None


class TokenRefreshRequest(BaseModel):
    """Request to Laravel POST /api/refresh-token"""
    refresh_token: str


class TokenRefreshResponse(BaseModel):
    """Response from Laravel POST /api/refresh-token"""
    success: bool
    access_token: Optional[str] = None
    error: Optional[str] = None


class LaravelHealthResponse(BaseModel):
    """Response from Laravel health check"""
    status: str
    timestamp: datetime
    version: Optional[str] = None
