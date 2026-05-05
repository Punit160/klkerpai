"""LLM service for SQL generation"""

import json
from typing import Dict, Optional
from app.utils.logger import get_logger
from config.settings import get_settings

logger = get_logger(__name__)


class LLMService:
    """Service for interacting with LLM to generate SQL"""
    
    def __init__(self):
        """Initialize LLM service"""
        self.settings = get_settings()
        self._validate_config()
    
    def _validate_config(self) -> None:
        """Validate LLM configuration"""
        if not self.settings.openai_api_key:
            logger.warning("OPENAI_API_KEY not configured")
    
    def build_sql_prompt(
        self,
        query: str,
        schema_context: str,
        error: Optional[str] = None,
        conversation_context: Optional[str] = None
    ) -> str:
        """
        Build prompt for LLM
        
        Args:
            query: User's natural language query
            schema_context: Database schema information
            error: Previous error message (for retry)
            conversation_context: Optional conversation history
        
        Returns:
            Formatted prompt
        """
        base_prompt = f"""You are an expert SQL query generator. Your task is to convert natural language queries to SQL.

RULES:
1. Generate ONLY SELECT queries
2. ALWAYS include a LIMIT clause (default 100, adjust based on context)
3. Only use tables and columns provided in the schema below
4. Write clear, efficient SQL
5. Return ONLY the SQL query, no explanations

{schema_context}

USER QUERY: {query}"""
        
        # Add error context if retrying
        if error:
            base_prompt += f"\n\nPREVIOUS ERROR: {error}"
            base_prompt += "\nPlease fix the SQL to resolve the error above."
        
        # Add conversation context if available
        if conversation_context:
            base_prompt += f"\n\nCONVERSATION CONTEXT:\n{conversation_context}"
        
        return base_prompt
    
    def generate_sql(
        self,
        query: str,
        schema_context: str,
        error: Optional[str] = None,
        conversation_context: Optional[str] = None
    ) -> str:
        """
        Generate SQL from natural language query
        
        Args:
            query: Natural language query
            schema_context: Database schema information
            error: Previous error message (for retry)
            conversation_context: Optional conversation history
        
        Returns:
            Generated SQL query
        """
        try:
            # Import here to avoid import errors if OpenAI not installed
            from openai import OpenAI
            
            client = OpenAI(api_key=self.settings.openai_api_key)
            
            prompt = self.build_sql_prompt(
                query,
                schema_context,
                error,
                conversation_context
            )
            
            logger.info(
                f"Calling LLM for SQL generation",
                extra={
                    "model": self.settings.openai_model,
                    "temperature": self.settings.openai_temperature,
                    "max_tokens": self.settings.openai_max_tokens
                }
            )
            
            response = client.chat.completions.create(
                model=self.settings.openai_model,
                messages=[
                    {"role": "system", "content": "You are a SQL query generator. Return ONLY valid SQL."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.settings.openai_temperature,
                max_tokens=self.settings.openai_max_tokens,
                timeout=self.settings.llm_request_timeout
            )
            
            sql = response.choices[0].message.content.strip()
            
            # Remove markdown code blocks if present
            if sql.startswith("```"):
                sql = sql.split("```")[1]
                if sql.startswith("sql"):
                    sql = sql[3:]
            sql = sql.strip()
            
            logger.info(
                f"SQL generated successfully",
                extra={
                    "tokens": response.usage.total_tokens,
                    "sql_length": len(sql)
                }
            )
            
            return sql
        
        except Exception as e:
            logger.error(f"Error generating SQL: {str(e)}")
            raise


class MockLLMService(LLMService):
    """Mock LLM service for testing without OpenAI API"""
    
    def generate_sql(
        self,
        query: str,
        schema_context: str,
        error: Optional[str] = None,
        conversation_context: Optional[str] = None
    ) -> str:
        """
        Generate mock SQL for testing
        
        Args:
            query: Natural language query
            schema_context: Database schema information
            error: Previous error message
            conversation_context: Optional conversation history
        
        Returns:
            Mock SQL query
        """
        logger.info("Using MockLLMService for testing")
        
        # Simple mock - just extract table name from schema
        lines = schema_context.split('\n')
        for line in lines:
            if line.startswith("Table "):
                table = line.split("Table ")[1].split("(")[0]
                # Return a basic SELECT query
                return f"SELECT * FROM {table} LIMIT 100"
        
        return "SELECT * FROM customers LIMIT 100"


def get_llm_service() -> LLMService:
    """
    Get LLM service instance
    
    Returns mock service if OpenAI API key not configured
    """
    settings = get_settings()
    
    if not settings.openai_api_key or settings.openai_api_key.startswith("sk-"):
        # Use mock for testing/development
        return MockLLMService()
    
    return LLMService()
