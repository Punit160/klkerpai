"""SQL validation and security checks"""

import re
import sqlparse
from typing import List, Tuple
from app.utils.logger import get_logger

logger = get_logger(__name__)


class SQLValidator:
    """Validates SQL queries for security and correctness"""
    
    # Dangerous keywords that must not appear in user queries
    DANGEROUS_KEYWORDS = [
        "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", 
        "TRUNCATE", "CREATE", "EXEC", "EXECUTE", "--", ";"
    ]
    
    # Only SELECT is allowed
    ALLOWED_COMMANDS = ["SELECT"]
    
    def __init__(self, allowed_tables: List[str] = None):
        """
        Initialize SQL validator
        
        Args:
            allowed_tables: List of allowed table names
        """
        self.allowed_tables = allowed_tables or []
        self.logger = get_logger(__name__)
    
    def validate(self, sql: str, allowed_tables: List[str] = None) -> Tuple[bool, str]:
        """
        Validate SQL query
        
        Args:
            sql: SQL query string
            allowed_tables: List of allowed tables (overrides init value)
        
        Returns:
            Tuple (is_valid, error_message)
        """
        tables_to_check = allowed_tables or self.allowed_tables
        
        # Check 1: Not empty
        if not sql or not sql.strip():
            return False, "SQL query is empty"
        
        # Check 2: Starts with SELECT
        sql_upper = sql.strip().upper()
        if not sql_upper.startswith("SELECT"):
            return False, "Only SELECT queries are allowed"
        
        # Check 3: Contains LIMIT
        if "LIMIT" not in sql_upper:
            return False, "Query must include LIMIT clause"
        
        # Check 4: No dangerous keywords
        for keyword in self.DANGEROUS_KEYWORDS:
            if keyword in sql_upper:
                return False, f"Query contains forbidden keyword: {keyword}"
        
        # Check 5: Extract tables and validate
        try:
            extracted_tables = self._extract_table_names(sql)
        except Exception as e:
            self.logger.error(f"Error extracting tables: {str(e)}")
            return False, f"Error parsing SQL: {str(e)}"
        
        if not extracted_tables:
            return False, "Could not extract table names from query"
        
        # Check 6: Validate tables are allowed
        if tables_to_check:
            for table in extracted_tables:
                if table.lower() not in [t.lower() for t in tables_to_check]:
                    return False, f"Table '{table}' is not allowed"
        
        # Check 7: Validate LIMIT value
        try:
            limit_valid, limit_msg = self._validate_limit(sql)
            if not limit_valid:
                return False, limit_msg
        except Exception as e:
            self.logger.error(f"Error validating LIMIT: {str(e)}")
            return False, f"Error validating LIMIT clause: {str(e)}"
        
        self.logger.info(
            f"SQL validation passed",
            extra={
                "tables": extracted_tables,
                "length": len(sql)
            }
        )
        
        return True, ""
    
    def _extract_table_names(self, sql: str) -> List[str]:
        """
        Extract table names from SQL query
        
        Args:
            sql: SQL query string
        
        Returns:
            List of table names
        """
        # Parse SQL
        parsed = sqlparse.parse(sql)
        if not parsed:
            return []
        
        tables = []
        
        for statement in parsed:
            # Find FROM and JOIN keywords
            from_seen = False
            join_seen = False
            
            for token in statement.tokens:
                # Skip whitespace and comments
                if token.is_whitespace or token.ttype is sqlparse.tokens.Comment.Single:
                    continue
                
                # Check for FROM keyword
                if token.ttype is sqlparse.tokens.Keyword and token.value.upper() == "FROM":
                    from_seen = True
                    continue
                
                # Check for JOIN keywords
                if token.ttype is sqlparse.tokens.Keyword and "JOIN" in token.value.upper():
                    join_seen = True
                    continue
                
                # Extract table name after FROM or JOIN
                if from_seen or join_seen:
                    if not token.is_whitespace:
                        table_name = token.value.strip()
                        # Remove aliases and clean up
                        table_name = re.split(r'\s+', table_name)[0]
                        # Remove backticks and quotes
                        table_name = table_name.strip('`"\'')
                        if table_name and table_name.upper() not in ["ON", "WHERE", "SELECT"]:
                            tables.append(table_name)
                        from_seen = False
                        join_seen = False
        
        return list(set(tables))  # Remove duplicates
    
    def _validate_limit(self, sql: str) -> Tuple[bool, str]:
        """
        Validate LIMIT clause
        
        Args:
            sql: SQL query string
        
        Returns:
            Tuple (is_valid, error_message)
        """
        # Find LIMIT clause
        match = re.search(r'LIMIT\s+(\d+)', sql, re.IGNORECASE)
        
        if not match:
            return False, "LIMIT clause missing or invalid"
        
        limit_value = int(match.group(1))
        
        # Check reasonable limit (not 0, not excessive)
        if limit_value == 0:
            return False, "LIMIT value must be greater than 0"
        
        if limit_value > 100000:
            return False, "LIMIT value too high (max 100000)"
        
        return True, ""


class SQLSanitizer:
    """Sanitize and normalize SQL queries"""
    
    @staticmethod
    def normalize(sql: str) -> str:
        """
        Normalize SQL query
        
        Args:
            sql: SQL query string
        
        Returns:
            Normalized query
        """
        # Remove extra whitespace
        sql = " ".join(sql.split())
        # Ensure single space after commas
        sql = re.sub(r',\s*', ', ', sql)
        return sql.strip()
    
    @staticmethod
    def prettify(sql: str) -> str:
        """
        Prettify SQL query for display
        
        Args:
            sql: SQL query string
        
        Returns:
            Prettified query
        """
        formatted = sqlparse.format(
            sql,
            reindent=True,
            keyword_case='upper'
        )
        return formatted


# Global instances
sql_validator = SQLValidator()
sql_sanitizer = SQLSanitizer()


def validate_sql(sql: str, allowed_tables: List[str] = None) -> Tuple[bool, str]:
    """
    Validate SQL query
    
    Args:
        sql: SQL query string
        allowed_tables: List of allowed tables
    
    Returns:
        Tuple (is_valid, error_message)
    """
    return sql_validator.validate(sql, allowed_tables)


def extract_table_names(sql: str) -> List[str]:
    """
    Extract table names from SQL
    
    Args:
        sql: SQL query string
    
    Returns:
        List of table names
    """
    return sql_validator._extract_table_names(sql)


def normalize_sql(sql: str) -> str:
    """
    Normalize SQL query
    
    Args:
        sql: SQL query string
    
    Returns:
        Normalized query
    """
    return sql_sanitizer.normalize(sql)
