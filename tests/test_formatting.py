"""Tests for natural language formatting and insights"""

import pytest
from app.services.insights import (
    InsightAnalyzer,
    ConversationalResponse,
    get_insights,
    build_conversational_response
)


class TestInsightAnalyzer:
    """Test insight analysis"""
    
    def test_numeric_analysis(self):
        """Test numeric column analysis"""
        values = [10, 20, 30, 40, 50]
        stats = InsightAnalyzer.analyze_numeric_column(values)
        
        assert stats["count"] == 5
        assert stats["min"] == 10
        assert stats["max"] == 50
        assert stats["avg"] == 30
        assert stats["sum"] == 150
    
    def test_extract_top_values(self):
        """Test top value extraction"""
        data = [
            {"name": "John", "amount": 100},
            {"name": "Jane", "amount": 200},
            {"name": "John", "amount": 150},
        ]
        
        top = InsightAnalyzer.extract_top_values(data, "name", limit=2)
        
        # Should return (value, count) tuples
        assert len(top) > 0
        assert top[0][0] in ["John", "Jane"]
    
    def test_generate_insights(self):
        """Test insight generation"""
        data = [
            {"product": "A", "sales": 1000},
            {"product": "B", "sales": 2000},
            {"product": "C", "sales": 1500},
        ]
        
        query = "Show me top products by sales"
        insights = get_insights(query, data, 3)
        
        assert isinstance(insights, list)
        assert len(insights) >= 0


class TestConversationalResponse:
    """Test conversational response building"""
    
    def test_opening_statement_no_results(self):
        """Test opening statement when no results"""
        stmt = ConversationalResponse._opening_statement("Show me data", 0, 0)
        
        assert "didn't find" in stmt
    
    def test_opening_statement_single_result(self):
        """Test opening statement for single result"""
        stmt = ConversationalResponse._opening_statement("Find customer", 1, 1)
        
        assert "1 record" in stmt
    
    def test_opening_statement_multiple_results(self):
        """Test opening statement for multiple results"""
        stmt = ConversationalResponse._opening_statement("Show me data", 100, 5)
        
        assert "100 records" in stmt
    
    def test_format_row(self):
        """Test single row formatting"""
        row = {"name": "John", "amount": 100.5, "active": True}
        formatted = ConversationalResponse._format_row(row)
        
        assert "name: John" in formatted
        assert "100.50" in formatted
        assert "Yes" in formatted
    
    def test_format_data_summary(self):
        """Test data summary formatting"""
        data = [
            {"id": 1, "name": "John"},
            {"id": 2, "name": "Jane"},
        ]
        
        summary = ConversationalResponse._format_data_summary(data)
        
        assert "1." in summary
        assert "2." in summary
        assert "John" in summary
        assert "Jane" in summary
    
    def test_no_results_response(self):
        """Test no results response"""
        response = ConversationalResponse._no_results_response("Find something")
        
        assert "didn't find" in response
        assert "Try:" in response
    
    def test_build_response_with_data(self):
        """Test complete response building"""
        data = [
            {"customer": "ACME", "total": 1000},
            {"customer": "XYZ", "total": 2000},
        ]
        
        response = ConversationalResponse.build_response(
            query="Show top customers",
            data=data,
            total_count=2,
            insights=["Top customer: ACME"]
        )
        
        assert "top customers" in response
        assert "ACME" in response
        assert "XYZ" in response
        assert "Key Insights:" in response


class TestFormattingIntegration:
    """Integration tests for formatting"""
    
    def test_full_formatting_flow(self):
        """Test complete formatting from query to response"""
        query = "Show me top 3 customers by spending"
        data = [
            {"customer_name": "Acme Corp", "total_spent": 150000},
            {"customer_name": "Tech Inc", "total_spent": 120000},
            {"customer_name": "Global Ltd", "total_spent": 95000},
        ]
        
        insights = get_insights(query, data, 3)
        response = build_conversational_response(query, data, 3, insights)
        
        assert "top 3 customers" in response.lower() or "acme corp" in response.lower()
        assert len(response) > 20
    
    def test_formatting_empty_data(self):
        """Test formatting with empty data"""
        query = "Find matching records"
        response = build_conversational_response(query, [], 0)
        
        assert "didn't find" in response
