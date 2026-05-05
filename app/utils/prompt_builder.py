"""Prompt building utilities for LLM"""

from typing import Optional, List


class PromptBuilder:
    """Builder for LLM prompts"""
    
    @staticmethod
    def build_sql_generation_prompt(
        query: str,
        schema_context: str,
        error: Optional[str] = None,
        conversation_context: Optional[str] = None
    ) -> str:
        """
        Build complete SQL generation prompt
        
        Args:
            query: User's natural language query
            schema_context: Database schema information
            error: Previous error message (for retry)
            conversation_context: Optional conversation history
        
        Returns:
            Complete prompt for LLM
        """
        prompt_parts = [
            "You are an expert SQL query generator for a business ERP system.",
            "",
            "CRITICAL RULES:",
            "1. Generate ONLY SELECT queries (never INSERT, UPDATE, DELETE, etc.)",
            "2. ALWAYS include a LIMIT clause (default 100)",
            "3. Use ONLY the tables and columns provided below",
            "4. Write efficient, clear SQL",
            "5. Return ONLY the SQL query - no explanations or markdown",
            "",
            "DATABASE SCHEMA:",
            schema_context,
            "",
            "USER QUERY:",
            query,
        ]
        
        # Add error context if retrying
        if error:
            prompt_parts.extend([
                "",
                "PREVIOUS ERROR:",
                f"The previous SQL failed with: {error}",
                "Please fix the SQL to resolve this error.",
            ])
        
        # Add conversation context if available
        if conversation_context:
            prompt_parts.extend([
                "",
                "CONVERSATION CONTEXT:",
                conversation_context,
                "",
                "Use this context to understand what the user is asking for.",
            ])
        
        prompt_parts.extend([
            "",
            "RESPONSE FORMAT:",
            "Return ONLY the SQL query. No explanations. No markdown."
        ])
        
        return "\n".join(prompt_parts)
    
    @staticmethod
    def build_clarification_message(options: List[str]) -> str:
        """
        Build clarification message for ambiguous queries
        
        Args:
            options: List of possible interpretations
        
        Returns:
            Formatted clarification message
        """
        message = "I found multiple data sources that could match your query:\n\n"
        
        for i, option in enumerate(options, 1):
            message += f"{i}. {option}\n"
        
        message += "\nPlease specify which one you're interested in, or be more specific in your query."
        
        return message
    
    @staticmethod
    def build_error_explanation(error_code: str, error_msg: str) -> str:
        """
        Build user-friendly error explanation
        
        Args:
            error_code: Error code
            error_msg: Technical error message
        
        Returns:
            User-friendly explanation
        """
        explanations = {
            "AMBIGUITY_ERROR": "I found multiple interpretations of your query. Please be more specific.",
            "VALIDATION_ERROR": "Your query couldn't be processed. Common issues: missing LIMIT clause, invalid table names.",
            "GENERATION_ERROR": "I couldn't generate a valid query. Try rephrasing your question.",
            "EXECUTION_ERROR": "The query couldn't be executed. Please try a different approach."
        }
        
        base = explanations.get(error_code, "An error occurred processing your query.")
        return f"{base}\n\nDetails: {error_msg}"
    
    @staticmethod
    def build_conversation_context(history: List[dict], max_messages: int = 2) -> str:
        """
        Build conversation context from history
        
        Args:
            history: List of conversation messages
            max_messages: Maximum recent messages to include
        
        Returns:
            Formatted conversation context
        """
        if not history or len(history) == 0:
            return ""
        
        # Keep only recent messages
        recent = history[-max_messages:]
        
        context_parts = []
        for msg in recent:
            role = msg.get('role', 'user').upper()
            content = msg.get('content', '')
            context_parts.append(f"{role}: {content}")
        
        return "\n".join(context_parts)
