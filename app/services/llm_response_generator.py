"""LLM-powered natural language response generation"""

from typing import List, Dict, Any, Optional, Tuple
from app.services.llm_service import get_llm_service
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LLMResponseGenerator:
    """Generate conversational responses using LLM"""
    
    @staticmethod
    def build_response_prompt(query: str, results: List[Dict[str, Any]], total_count: int) -> str:
        """Build prompt for LLM to generate natural language response"""
        
        # Format results for the prompt
        if not results:
            results_text = "No results found"
        else:
            results_text = "Results:\n"
            for i, row in enumerate(results[:10], 1):  # Show first 10 rows
                row_str = " | ".join([f"{k}: {v}" for k, v in row.items()])
                results_text += f"{i}. {row_str}\n"
            if len(results) > 10:
                results_text += f"... and {len(results) - 10} more records\n"
        
        prompt = f"""You are a helpful database assistant. Convert these query results into a natural, conversational response that a human would understand.

User's Question: {query}

Database Results ({total_count} total records):
{results_text}

Guidelines:
1. Write in a friendly, conversational tone (like talking to a friend)
2. Summarize the key information from the results
3. Highlight important patterns or insights you notice
4. If there are no results, explain what might be wrong
5. Keep the response concise but informative (2-4 sentences)
6. Use simple language, avoid technical jargon
7. If there are numeric patterns (high/low values), mention them
8. Make it sound natural, not like a database dump

Natural Language Response:"""
        
        return prompt
    
    @staticmethod
    def generate_conversational_response(
        query: str,
        results: Optional[List[Dict[str, Any]]],
        total_count: int
    ) -> Tuple[str, bool]:
        """
        Generate conversational response using LLM
        
        Args:
            query: Original user query
            results: Database results
            total_count: Total number of results
        
        Returns:
            Tuple of (response_text, success)
        """
        try:
            logger.info(
                f"Generating LLM response",
                extra={
                    "query": query,
                    "result_count": len(results) if results else 0,
                    "total_count": total_count
                }
            )
            
            llm_service = get_llm_service()
            
            # Build prompt
            prompt = LLMResponseGenerator.build_response_prompt(
                query=query,
                results=results or [],
                total_count=total_count
            )
            
            # Generate response
            response = llm_service.generate_sql(
                query=prompt,
                schema_context="",  # Not needed for response generation
                error=None,
                conversation_context=None
            )
            
            # Check if response looks like SQL (mock service might return SQL)
            response = response.strip()
            if response.upper().startswith('SELECT') or response.upper().startswith('SELECT *'):
                # This is SQL, not a response - use fallback instead
                return "", False
            
            logger.info(
                f"LLM response generated successfully",
                extra={
                    "query": query,
                    "response_length": len(response)
                }
            )
            
            return response, True
        
        except Exception as e:
            logger.error(f"Error generating LLM response: {str(e)}")
            return "", False


class FallbackResponseGenerator:
    """Fallback to heuristic-based responses when LLM is unavailable"""
    
    @staticmethod
    def generate_response(
        query: str,
        results: Optional[List[Dict[str, Any]]],
        total_count: int
    ) -> str:
        """Generate basic response using heuristics"""
        
        if not results:
            return f"I didn't find any results for '{query}'. Try adjusting your search criteria."
        
        result_count = len(results)
        
        # Opening
        if result_count == 1:
            response = f"Found 1 record for '{query}'.\n\n"
        else:
            response = f"Found {result_count} records (out of {total_count} total) for '{query}'.\n\n"
        
        # Format results
        for i, row in enumerate(results[:5], 1):
            row_str = " • ".join([f"{k}: {v}" for k, v in row.items()])
            response += f"{i}. {row_str}\n"
        
        if result_count > 5:
            response += f"\n... and {result_count - 5} more records.\n"
        
        return response
