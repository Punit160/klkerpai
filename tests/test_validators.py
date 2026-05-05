"""Tests for SQL validation"""

import pytest
from app.core.validators import validate_sql, extract_table_names, SQLValidator


class TestSQLValidator:
    """Test SQL validation"""
    
    def test_valid_select_query(self):
        """Test valid SELECT query"""
        sql = "SELECT * FROM customers LIMIT 100"
        is_valid, error = validate_sql(sql, ["customers"])
        
        assert is_valid
        assert error == ""
    
    def test_invalid_insert_query(self):
        """Test INSERT query rejection"""
        sql = "INSERT INTO customers VALUES (...)"
        is_valid, error = validate_sql(sql)
        
        assert not is_valid
        assert "select" in error.lower()
    
    def test_missing_limit(self):
        """Test LIMIT requirement"""
        sql = "SELECT * FROM customers"
        is_valid, error = validate_sql(sql)
        
        assert not is_valid
        assert "limit" in error.lower()
    
    def test_extract_tables(self):
        """Test table extraction"""
        sql = "SELECT * FROM customers JOIN orders ON customers.id = orders.customer_id LIMIT 100"
        tables = extract_table_names(sql)
        
        assert "customers" in tables
        assert "orders" in tables
    
    def test_table_whitelist(self):
        """Test table whitelist validation"""
        sql = "SELECT * FROM customers LIMIT 100"
        allowed_tables = ["orders"]  # customers not allowed
        
        is_valid, error = validate_sql(sql, allowed_tables)
        
        assert not is_valid
        assert "not allowed" in error.lower()
    
    def test_dangerous_keywords(self):
        """Test dangerous keyword detection"""
        dangerous_queries = [
            "DROP TABLE customers",
            "ALTER TABLE customers ADD COLUMN x",
            "DELETE FROM customers",
            "TRUNCATE TABLE customers"
        ]
        
        for sql in dangerous_queries:
            is_valid, error = validate_sql(sql)
            assert not is_valid, f"Should reject: {sql}"
