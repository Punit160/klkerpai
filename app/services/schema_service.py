"""Schema management service"""

from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from app.utils.logger import get_logger
from app.core.schema import schema_metadata, schema_filter

logger = get_logger(__name__)


class SchemaService:
    """Service for managing database schema"""
    
    def __init__(self):
        """Initialize schema service"""
        self.schema_metadata = schema_metadata
        self.schema_filter = schema_filter
        self.cache = {}
        self.cache_ttl = 600  # 10 minutes
    
    def get_relevant_tables(
        self,
        query: str,
        max_tables: int = 5,
        min_score: float = 0.0
    ) -> List[str]:
        """
        Get relevant tables for a query
        
        Args:
            query: Natural language query
            max_tables: Maximum number of tables
            min_score: Minimum score threshold
        
        Returns:
            List of relevant table names
        """
        tables = self.schema_filter.get_relevant_tables(
            query,
            max_tables=max_tables,
            min_score=min_score
        )
        
        logger.info(
            f"Retrieved relevant tables",
            extra={
                "query": query[:100],
                "tables": tables,
                "count": len(tables)
            }
        )
        
        return tables
    
    def detect_ambiguity(
        self,
        query: str,
        threshold: float = 0.1
    ) -> Tuple[bool, List[str]]:
        """
        Detect if query has ambiguous table selection
        
        Args:
            query: Natural language query
            threshold: Score difference threshold
        
        Returns:
            Tuple (is_ambiguous, similar_tables)
        """
        is_ambiguous, tables = self.schema_filter.detect_ambiguity(
            query,
            threshold=threshold
        )
        
        if is_ambiguous:
            logger.info(
                f"Query ambiguity detected",
                extra={
                    "query": query[:100],
                    "ambiguous_tables": tables
                }
            )
        
        return is_ambiguous, tables
    
    def build_schema_context(self, table_names: List[str]) -> str:
        """
        Build schema context for LLM
        
        Args:
            table_names: List of table names
        
        Returns:
            Formatted schema context
        """
        context = self.schema_metadata.build_schema_context(table_names)
        
        logger.info(
            f"Built schema context",
            extra={
                "tables": table_names,
                "context_size": len(context)
            }
        )
        
        return context
    
    def get_table_info(self, table_name: str) -> Dict:
        """
        Get information about a table
        
        Args:
            table_name: Table name
        
        Returns:
            Table information dictionary
        """
        return self.schema_metadata.get_table_info(table_name)
    
    def get_all_tables(self) -> List[str]:
        """
        Get all available tables
        
        Returns:
            List of table names
        """
        return self.schema_metadata.get_all_tables()
    
    def score_tables(self, query: str) -> Dict[str, float]:
        """
        Score all tables for a query
        
        Args:
            query: Natural language query
        
        Returns:
            Dictionary mapping tables to scores
        """
        return self.schema_filter.score_tables(query)


# Global instance
schema_service = SchemaService()


def get_schema_service() -> SchemaService:
    """Get schema service instance"""
    return schema_service
