"""Pydantic models for API requests and responses"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from enum import Enum


class ResponseType(str, Enum):
    """Response type enumeration"""
    SQL = "sql"
    AMBIGUITY = "ambiguity"
    ERROR = "error"


class ErrorType(str, Enum):
    """Error type enumeration"""
    AMBIGUITY_ERROR = "ambiguity_error"
    VALIDATION_ERROR = "validation_error"
    GENERATION_ERROR = "generation_error"
    EXECUTION_ERROR = "execution_error"
    RATE_LIMIT_ERROR = "rate_limit_error"


class QueryRequest(BaseModel):
    """User query request"""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "Show me top 10 customers by revenue",
                "user_id": "user_123",
                "session_id": "sess_456"
            }
        }
    )
    
    query: str = Field(..., description="Natural language query")
    user_id: Optional[str] = Field(None, description="User identifier")
    session_id: Optional[str] = Field(None, description="Session identifier")
    history: Optional[List[Dict[str, str]]] = Field(None, description="Conversation history (optional)")


class SQLResponse(BaseModel):
    """Successful SQL generation response"""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "type": "sql",
                "sql": "SELECT customer_name, SUM(amount) FROM transactions GROUP BY customer_name LIMIT 100",
                "tables_used": ["transactions"],
                "confidence": 0.95,
                "explanation": "Aggregates total sales per customer, limited to 100 results",
                "natural_language": "I found the top customers by their total spending:\n\n1. Acme Corp • Total: $125,000\n2. Tech Solutions • Total: $98,500\n3. Global Industries • Total: $87,200\n\nKey Insights:\n• Acme Corp is your biggest customer\n• Top 3 customers account for $310,700 in revenue"
            }
        }
    )
    
    type: ResponseType = ResponseType.SQL
    sql: str = Field(..., description="Generated SQL query")
    tables_used: List[str] = Field(..., description="Tables used in query")
    confidence: float = Field(..., description="Confidence score (0-1)")
    explanation: str = Field(..., description="Technical explanation of what query does")
    natural_language: Optional[str] = Field(
        None, 
        description="Natural language explanation (would be populated after query execution with results)"
    )


class AmbiguityResponse(BaseModel):
    """Ambiguity detected response"""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "type": "ambiguity",
                "message": "I found multiple data sources. Please specify which one:",
                "options": ["orders", "order_items", "online_orders"]
            }
        }
    )
    
    type: ResponseType = ResponseType.AMBIGUITY
    message: str = Field(..., description="Clarification message")
    options: List[str] = Field(..., description="Available options")


class ErrorResponse(BaseModel):
    """Error response"""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "type": "error",
                "error_code": "VALIDATION_ERROR",
                "message": "Invalid query format",
                "details": {"field": "query", "reason": "Empty query"}
            }
        }
    )
    
    type: ResponseType = ResponseType.ERROR
    error_code: str = Field(..., description="Error code")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")


# Union type for all possible responses
QueryResponse = SQLResponse | AmbiguityResponse | ErrorResponse
