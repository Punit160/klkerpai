"""Query endpoints"""

from fastapi import APIRouter, HTTPException, status
from app.models.schemas import QueryRequest, SQLResponse, AmbiguityResponse, ErrorResponse, ResponseType, ErrorType
from app.services.schema_service import get_schema_service
from app.services.llm_service import get_llm_service
from app.services.llm_response_generator import LLMResponseGenerator, FallbackResponseGenerator
from app.services.laravel_service import LaravelService
from app.core.validators import validate_sql, normalize_sql, extract_table_names
from app.cache.schema_cache import init_schema_cache, get_schema_cache
from app.utils.request_tracker import create_request_tracker
from app.utils.logger import get_logger
from config.settings import get_settings, get_laravel_client

logger = get_logger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])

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


@router.post("/query")
async def generate_query(request: QueryRequest):
    """
    Generate SQL from natural language query
    
    Args:
        request: QueryRequest with natural language query
    
    Returns:
        SQLResponse, AmbiguityResponse, or ErrorResponse
    """
    try:
        query = request.query.strip()
        
        # Validate input
        if not query:
            logger.warning("Empty query received")
            return ErrorResponse(
                type=ResponseType.ERROR,
                error_code=ErrorType.VALIDATION_ERROR,
                message="Query cannot be empty"
            )
        
        # Get services
        schema_service = get_schema_service()
        llm_service = get_llm_service()
        
        logger.info(
            f"Processing query",
            extra={
                "user_id": request.user_id,
                "session_id": request.session_id,
                "query": query[:100]
            }
        )
        
        # Step 1: Detect ambiguity
        is_ambiguous, ambiguous_tables = schema_service.detect_ambiguity(query)
        
        if is_ambiguous:
            logger.info(f"Ambiguity detected: {ambiguous_tables}")
            return AmbiguityResponse(
                type=ResponseType.AMBIGUITY,
                message="I found multiple data sources that could match your query. Please specify which one:",
                options=ambiguous_tables
            )
        
        # Step 2: Get relevant tables
        relevant_tables = schema_service.get_relevant_tables(query)
        
        if not relevant_tables:
            logger.warning("No relevant tables found")
            return ErrorResponse(
                type=ResponseType.ERROR,
                error_code=ErrorType.GENERATION_ERROR,
                message="Could not find relevant data sources for your query. Try being more specific."
            )
        
        # Step 3: Build schema context
        schema_context = schema_service.build_schema_context(relevant_tables)
        
        # Step 4: Build conversation context if available
        conversation_context = None
        if request.history and len(request.history) > 0:
            # Keep last 2-3 messages
            recent_history = request.history[-2:]
            conversation_context = "\n".join([
                f"{msg['role'].upper()}: {msg['content']}" 
                for msg in recent_history
            ])
        
        # Step 5: Generate SQL
        try:
            sql = llm_service.generate_sql(
                query,
                schema_context,
                conversation_context=conversation_context
            )
        except Exception as e:
            logger.error(f"SQL generation failed: {str(e)}")
            return ErrorResponse(
                type=ResponseType.ERROR,
                error_code=ErrorType.GENERATION_ERROR,
                message="Failed to generate SQL. Please try rephrasing your query."
            )
        
        # Step 6: Validate SQL
        is_valid, error_msg = validate_sql(sql, relevant_tables)
        
        if not is_valid:
            logger.warning(f"SQL validation failed: {error_msg}")
            return ErrorResponse(
                type=ResponseType.ERROR,
                error_code=ErrorType.VALIDATION_ERROR,
                message=f"Generated query is invalid: {error_msg}",
                details={"validation_error": error_msg}
            )
        
        # Step 7: Extract tables from generated SQL
        extracted_tables = extract_table_names(sql)
        
        # Step 8: Calculate confidence score
        # Simple heuristic: higher if all generated tables were in relevant list
        matches = sum(1 for t in extracted_tables if t.lower() in [r.lower() for r in relevant_tables])
        confidence = matches / len(extracted_tables) if extracted_tables else 0.5
        confidence = min(0.99, confidence)  # Cap at 0.99
        
        logger.info(
            f"Query processed successfully",
            extra={
                "user_id": request.user_id,
                "tables": extracted_tables,
                "confidence": confidence
            }
        )
        
        # Step 9: Execute SQL against Laravel database
        tracker = create_request_tracker()
        laravel_service = await get_laravel_service()
        
        logger.info(f"Executing SQL against Laravel database")
        execution_response = await laravel_service.execute_query(
            sql=sql,
            request_id=tracker.get_request_id(),
            tracker=tracker
        )
        
        if not execution_response.success:
            logger.error(f"SQL execution failed: {execution_response.error}")
            return ErrorResponse(
                type=ResponseType.ERROR,
                error_code=ErrorType.GENERATION_ERROR,
                message=f"Failed to execute query: {execution_response.error}",
                details={"execution_error": execution_response.error}
            )
        
        # Step 10: Format results as natural language response
        results = execution_response.data or []
        natural_language = None
        
        try:
            response_text, success = LLMResponseGenerator.generate_conversational_response(
                query=request.query,
                results=results,
                total_count=execution_response.row_count
            )
            
            if success:
                natural_language = response_text
            else:
                # Fallback to heuristic response
                natural_language = FallbackResponseGenerator.generate_response(
                    query=request.query,
                    results=results,
                    total_count=execution_response.row_count
                )
        except Exception as e:
            logger.warning(f"Failed to generate natural language response: {str(e)}")
            # Use fallback
            natural_language = FallbackResponseGenerator.generate_response(
                query=request.query,
                results=results,
                total_count=execution_response.row_count
            )
        
        return SQLResponse(
            type=ResponseType.SQL,
            sql=sql,
            tables_used=extracted_tables,
            confidence=confidence,
            explanation=f"Query uses {', '.join(extracted_tables)} table(s) to fetch the requested information.",
            natural_language=natural_language
        )
    
    except Exception as e:
        logger.error(f"Unexpected error processing query: {str(e)}")
        return ErrorResponse(
            type=ResponseType.ERROR,
            error_code=ErrorType.GENERATION_ERROR,
            message="An unexpected error occurred. Please try again later."
        )


def _generate_mock_results(tables: list, count: int = 3) -> list:
    """
    DEPRECATED: This was used for mock results in Phase 1
    
    Now replaced with real Laravel API calls via LaravelService
    """
    pass



@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "KLK Chat API"
    }


@router.get("/schema")
async def get_schema():
    """Get available tables and their information"""
    try:
        schema_service = get_schema_service()
        tables = schema_service.get_all_tables()
        
        schema_info = {}
        for table in tables:
            info = schema_service.get_table_info(table)
            schema_info[table] = info
        
        return {
            "tables": tables,
            "schema": schema_info
        }
    except Exception as e:
        logger.error(f"Error retrieving schema: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve schema"
        )
