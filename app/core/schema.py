"""Schema management and filtering logic"""

import json
from typing import Dict, List, Tuple
from app.utils.logger import get_logger

logger = get_logger(__name__)


class SchemaMetadata:
    """Database schema metadata with tables and column information"""
    
    # Fixture schema - in production, this will be fetched from Laravel
    SCHEMA = {
        "customers": {
            "columns": ["id", "name", "email", "city", "country", "phone"],
            "description": "Customer master data with contact information",
            "keywords": ["customer", "client", "buyer", "account", "contact"]
        },
        "orders": {
            "columns": ["id", "order_number", "customer_id", "order_date", "total_amount", "status"],
            "description": "Sales orders with amounts and dates",
            "keywords": ["order", "purchase", "sale", "booking", "transaction"]
        },
        "order_items": {
            "columns": ["id", "order_id", "product_id", "quantity", "unit_price", "line_total"],
            "description": "Individual line items within orders",
            "keywords": ["order_item", "line_item", "product", "quantity"]
        },
        "transactions": {
            "columns": ["id", "customer_id", "amount", "transaction_date", "type", "status"],
            "description": "All financial transactions including payments and adjustments",
            "keywords": ["transaction", "payment", "revenue", "income", "financial"]
        },
        "products": {
            "columns": ["id", "name", "sku", "description", "price", "category_id", "stock"],
            "description": "Product catalog with pricing and inventory",
            "keywords": ["product", "item", "goods", "sku", "price"]
        },
        "categories": {
            "columns": ["id", "name", "description", "parent_id"],
            "description": "Product categories for classification",
            "keywords": ["category", "classification", "type"]
        },
        "invoices": {
            "columns": ["id", "invoice_number", "customer_id", "order_id", "invoice_date", "due_date", "amount", "status"],
            "description": "Invoices generated from orders",
            "keywords": ["invoice", "bill", "billing"]
        },
        "payments": {
            "columns": ["id", "invoice_id", "amount", "payment_date", "payment_method", "status"],
            "description": "Payment records against invoices",
            "keywords": ["payment", "paid", "receipt"]
        },
        "employees": {
            "columns": ["id", "name", "email", "department", "position", "hire_date", "salary"],
            "description": "Employee information and payroll data",
            "keywords": ["employee", "staff", "user", "person", "team member"]
        },
        "departments": {
            "columns": ["id", "name", "description", "manager_id"],
            "description": "Organization departments",
            "keywords": ["department", "division", "team"]
        }
    }
    
    def __init__(self):
        """Initialize schema metadata"""
        self.schema = self.SCHEMA
        logger.info(f"SchemaMetadata initialized with {len(self.schema)} tables")
    
    def get_all_tables(self) -> List[str]:
        """Get list of all available tables"""
        return list(self.schema.keys())
    
    def get_table_info(self, table_name: str) -> Dict:
        """Get metadata for a specific table"""
        if table_name not in self.schema:
            return {}
        return self.schema[table_name]
    
    def build_schema_context(self, table_names: List[str]) -> str:
        """
        Build schema context string for LLM
        
        Args:
            table_names: List of table names to include
        
        Returns:
            Formatted schema context string
        """
        if not table_names:
            return ""
        
        schema_text = "Database Schema:\n\n"
        
        for table_name in table_names:
            if table_name not in self.schema:
                continue
            
            table_info = self.schema[table_name]
            columns = ", ".join(table_info["columns"])
            description = table_info.get("description", "")
            
            schema_text += f"Table {table_name}({columns})\n"
            if description:
                schema_text += f"  Description: {description}\n"
            schema_text += "\n"
        
        return schema_text


class SchemaFilter:
    """Schema filtering with hybrid scoring"""
    
    def __init__(self, schema_metadata: SchemaMetadata):
        """
        Initialize schema filter
        
        Args:
            schema_metadata: SchemaMetadata instance
        """
        self.schema = schema_metadata
        self.logger = get_logger(__name__)
    
    def _keyword_score(self, query: str, keywords: List[str]) -> float:
        """
        Calculate keyword matching score
        
        Args:
            query: Normalized query string
            keywords: List of keywords for table
        
        Returns:
            Score between 0 and 1
        """
        query_lower = query.lower()
        matches = sum(1 for kw in keywords if kw.lower() in query_lower)
        
        if not keywords:
            return 0.0
        
        return min(matches / len(keywords), 1.0)
    
    def _description_score(self, query: str, description: str) -> float:
        """
        Calculate description matching score
        
        Args:
            query: Normalized query string
            description: Table description
        
        Returns:
            Score between 0 and 1
        """
        if not description:
            return 0.0
        
        query_words = set(query.lower().split())
        description_words = set(description.lower().split())
        
        intersection = query_words & description_words
        if not query_words:
            return 0.0
        
        return len(intersection) / len(query_words)
    
    def score_tables(self, query: str) -> Dict[str, float]:
        """
        Score all tables based on query
        
        Uses hybrid scoring:
        - Keyword match: weight 2
        - Description match: weight 3
        
        Args:
            query: Natural language query
        
        Returns:
            Dictionary mapping table names to scores
        """
        scores = {}
        
        for table_name, table_info in self.schema.schema.items():
            keywords = table_info.get("keywords", [])
            description = table_info.get("description", "")
            
            kw_score = self._keyword_score(query, keywords)
            desc_score = self._description_score(query, description)
            
            # Hybrid scoring with weights
            final_score = (kw_score * 2) + (desc_score * 3)
            final_score = final_score / 5  # Normalize to 0-1
            
            scores[table_name] = final_score
        
        return scores
    
    def get_relevant_tables(self, query: str, max_tables: int = 5, min_score: float = 0.0) -> List[str]:
        """
        Get most relevant tables for query
        
        Args:
            query: Natural language query
            max_tables: Maximum number of tables to return
            min_score: Minimum score threshold
        
        Returns:
            List of table names sorted by relevance
        """
        scores = self.score_tables(query)
        
        # Filter by minimum score and sort
        relevant = [
            (table, score) for table, score in scores.items()
            if score >= min_score
        ]
        
        relevant.sort(key=lambda x: x[1], reverse=True)
        
        # Extract table names and limit
        tables = [table for table, _ in relevant[:max_tables]]
        
        self.logger.info(
            f"Selected tables for query",
            extra={
                "tables": tables,
                "scores": {t: s for t, s in relevant[:max_tables]}
            }
        )
        
        return tables
    
    def detect_ambiguity(self, query: str, threshold: float = 0.1) -> Tuple[bool, List[str]]:
        """
        Detect if query is ambiguous (multiple similar scores)
        
        Args:
            query: Natural language query
            threshold: Threshold for score difference
        
        Returns:
            Tuple (is_ambiguous, similar_tables)
        """
        scores = self.score_tables(query)
        
        # Filter tables with scores > 0
        valid_scores = [(t, s) for t, s in scores.items() if s > 0]
        valid_scores.sort(key=lambda x: x[1], reverse=True)
        
        if len(valid_scores) < 2:
            return False, []
        
        # Check if top 2 scores are similar
        top_score = valid_scores[0][1]
        second_score = valid_scores[1][1]
        
        if top_score == 0:
            return False, []
        
        score_diff = (top_score - second_score) / top_score
        
        if score_diff < threshold:
            # Ambiguous: return all tables within threshold
            similar = [
                t for t, s in valid_scores
                if top_score - s <= (threshold * top_score)
            ]
            return True, similar[:5]
        
        return False, []


# Global instances
schema_metadata = SchemaMetadata()
schema_filter = SchemaFilter(schema_metadata)


def get_schema_metadata() -> SchemaMetadata:
    """Get schema metadata instance"""
    return schema_metadata


def get_schema_filter() -> SchemaFilter:
    """Get schema filter instance"""
    return schema_filter
