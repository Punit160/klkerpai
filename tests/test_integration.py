"""Integration tests for API endpoints"""

import pytest
from app.models.schemas import ResponseType


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/api/chat/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_get_schema(client):
    """Test schema endpoint"""
    response = client.get("/api/chat/schema")
    
    assert response.status_code == 200
    data = response.json()
    assert "tables" in data
    assert "schema" in data
    assert len(data["tables"]) > 0


def test_query_endpoint_empty_query(client):
    """Test query endpoint with empty query"""
    response = client.post(
        "/api/chat/query",
        json={"query": ""}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["type"] == ResponseType.ERROR


def test_query_endpoint_valid_query(client):
    """Test query endpoint with valid query"""
    response = client.post(
        "/api/chat/query",
        json={"query": "Show me all customers"}
    )
    
    assert response.status_code == 200
    data = response.json()
    # Response type could be SQL, AMBIGUITY, or ERROR depending on LLM
    assert "type" in data
    assert data["type"] in [ResponseType.SQL, ResponseType.AMBIGUITY, ResponseType.ERROR]


def test_query_endpoint_with_history(client):
    """Test query endpoint with conversation history"""
    history = [
        {"role": "user", "content": "Show me sales data"},
        {"role": "assistant", "content": "I can help with that"}
    ]
    
    response = client.post(
        "/api/chat/query",
        json={
            "query": "For the top 10",
            "history": history,
            "user_id": "user_123"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "type" in data


def test_root_endpoint(client):
    """Test root endpoint - returns HTML UI"""
    response = client.get("/")
    
    assert response.status_code == 200
    # Root endpoint now returns HTML by default
    # Check for HTML content
    assert "<!DOCTYPE html>" in response.text or "<html" in response.text


def test_format_results_endpoint(client):
    """Test result formatting endpoint"""
    response = client.post(
        "/api/chat/format-results",
        json={
            "query": "Show me top customers",
            "results": [
                {"name": "ACME", "revenue": 100000},
                {"name": "XYZ", "revenue": 75000}
            ],
            "total_count": 2
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "natural_language" in data
    assert "insights" in data
    assert data["original_query"] == "Show me top customers"


def test_demo_natural_language_endpoint(client):
    """Test demo natural language endpoint"""
    response = client.get("/api/chat/demo-natural-language")
    
    assert response.status_code == 200
    data = response.json()
    assert "demos" in data
    assert len(data["demos"]) > 0
    assert "formatted_response" in data["demos"][0]
