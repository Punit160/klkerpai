"""Response formatting endpoint - demonstrates natural language output"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from app.services.insights import build_conversational_response, get_insights
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/chat", tags=["formatting"])


class FormatResultsRequest(BaseModel):
    """Request to format results as natural language"""
    
    query: str = Field(..., description="Original user query")
    results: Optional[List[Dict[str, Any]]] = Field(None, description="Sample results to format")
    total_count: int = Field(0, description="Total records count")


class FormattedResponse(BaseModel):
    """Formatted response with natural language"""
    
    original_query: str
    natural_language: str
    insights: List[str]
    result_count: int
    total_count: int


@router.post("/format-results")
async def format_results_endpoint(request: FormatResultsRequest) -> FormattedResponse:
    """
    Format query results as natural language
    
    This endpoint demonstrates how results would be formatted for end users.
    
    Args:
        request: Query and sample results
    
    Returns:
        Formatted natural language response with insights
    """
    try:
        logger.info(
            f"Formatting results for query",
            extra={
                "query": request.query,
                "result_count": len(request.results) if request.results else 0,
                "total_count": request.total_count
            }
        )
        
        # Get insights
        insights = get_insights(request.query, request.results or [], request.total_count)
        
        # Build conversational response
        natural_language = build_conversational_response(
            query=request.query,
            data=request.results,
            total_count=request.total_count,
            insights=insights
        )
        
        return FormattedResponse(
            original_query=request.query,
            natural_language=natural_language,
            insights=insights,
            result_count=len(request.results) if request.results else 0,
            total_count=request.total_count
        )
    
    except Exception as e:
        logger.error(f"Error formatting results: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to format results"
        )


@router.get("/demo-natural-language")
async def demo_natural_language():
    """
    Demonstration endpoint showing natural language output
    
    Shows how results are formatted for different types of queries
    """
    
    demos = [
        {
            "query": "Show me top customers",
            "sample_results": [
                {"customer_name": "Acme Corp", "total_amount": 125000},
                {"customer_name": "Tech Solutions", "total_amount": 98500},
                {"customer_name": "Global Industries", "total_amount": 87200}
            ],
            "total_count": 3
        },
        {
            "query": "List recent orders with amounts",
            "sample_results": [
                {"order_id": "ORD-001", "customer": "ABC Ltd", "amount": 5000, "date": "2026-05-01"},
                {"order_id": "ORD-002", "customer": "XYZ Inc", "amount": 8500, "date": "2026-05-02"},
            ],
            "total_count": 2
        }
    ]
    
    formatted_demos = []
    
    for demo in demos:
        formatted = build_conversational_response(
            query=demo["query"],
            data=demo["sample_results"],
            total_count=demo["total_count"],
            insights=get_insights(
                demo["query"],
                demo["sample_results"],
                demo["total_count"]
            )
        )
        
        formatted_demos.append({
            "query": demo["query"],
            "formatted_response": formatted
        })
    
    return {
        "message": "Natural Language Response Demonstrations",
        "demos": formatted_demos
    }
