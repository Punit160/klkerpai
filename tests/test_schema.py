"""Tests for schema filtering"""

import pytest
from app.core.schema import SchemaFilter, SchemaMetadata, schema_filter


class TestSchemaFilter:
    """Test schema filtering functionality"""
    
    def test_keyword_score(self):
        """Test keyword matching score"""
        schema_metadata = SchemaMetadata()
        filter = SchemaFilter(schema_metadata)
        
        # Test exact keyword match
        score = filter._keyword_score("customer", ["customer", "client"])
        assert score > 0
        
        # Test no match
        score = filter._keyword_score("xyz", ["customer"])
        assert score == 0
    
    def test_get_relevant_tables(self):
        """Test relevant table selection"""
        query = "Show me top customers"
        tables = schema_filter.get_relevant_tables(query, max_tables=5)
        
        assert isinstance(tables, list)
        assert len(tables) > 0
        assert "customers" in tables
    
    def test_detect_ambiguity(self):
        """Test ambiguity detection"""
        # Query that should be unambiguous
        query = "Show me all customers"
        is_ambiguous, tables = schema_filter.detect_ambiguity(query)
        
        assert isinstance(is_ambiguous, bool)
        assert isinstance(tables, list)
    
    def test_score_tables(self):
        """Test table scoring"""
        query = "sales revenue"
        scores = schema_filter.score_tables(query)
        
        assert isinstance(scores, dict)
        assert len(scores) > 0
        assert all(0 <= score <= 1 for score in scores.values())
    
    def test_build_schema_context(self):
        """Test schema context building"""
        schema_metadata = SchemaMetadata()
        
        context = schema_metadata.build_schema_context(["customers", "orders"])
        
        assert "customers" in context
        assert "orders" in context
        assert "Table" in context
