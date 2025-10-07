import pytest
import httpx
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import sys
import os

# Add the parent directory to the path so we can import main
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app

client = TestClient(app)

def test_root_endpoint():
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["message"] == "Finance Stock API"

def test_health_endpoint():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data

@patch('main.FINNHUB_API_KEY', 'test_api_key')
@patch('httpx.AsyncClient.get')
@pytest.mark.asyncio
async def test_get_stock_quote_success(mock_get):
    """Test successful stock quote retrieval"""
    # Mock the API response
    mock_response = AsyncMock()
    mock_response.json.return_value = {
        "c": 150.25,  # current price
        "d": 2.15,    # change
        "dp": 1.45,   # percent change
        "h": 151.20,  # high
        "l": 148.80,  # low
        "o": 149.50,  # open
        "pc": 148.10  # previous close
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value.__aenter__.return_value = mock_response
    
    response = client.get("/quote/AAPL")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "AAPL"
    assert data["current_price"] == 150.25

def test_get_stock_quote_no_api_key():
    """Test stock quote without API key"""
    with patch('main.FINNHUB_API_KEY', None):
        response = client.get("/quote/AAPL")
        assert response.status_code == 500
        assert "API key not configured" in response.json()["detail"]

@patch('main.FINNHUB_API_KEY', 'test_api_key')
@patch('httpx.AsyncClient.get')
@pytest.mark.asyncio
async def test_get_multiple_stock_quotes_success(mock_get):
    """Test successful multiple stock quotes retrieval"""
    # Mock the API response for multiple symbols
    mock_response = AsyncMock()
    mock_response.json.return_value = {
        "c": 150.25,  # current price
        "d": 2.15,    # change
        "dp": 1.45,   # percent change
        "h": 151.20,  # high
        "l": 148.80,  # low
        "o": 149.50,  # open
        "pc": 148.10  # previous close
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value.__aenter__.return_value = mock_response
    
    response = client.get("/quotes?symbols=AAPL,GOOGL")
    assert response.status_code == 200
    data = response.json()
    assert data["total_requested"] == 2
    assert data["successful_quotes"] == 2
    assert len(data["quotes"]) == 2
    assert data["requested_symbols"] == ["AAPL", "GOOGL"]

def test_get_multiple_stock_quotes_no_symbols():
    """Test multiple quotes without symbols"""
    response = client.get("/quotes?symbols=")
    assert response.status_code == 400
    assert "No valid symbols provided" in response.json()["detail"]

def test_get_multiple_stock_quotes_too_many_symbols():
    """Test multiple quotes with too many symbols"""
    symbols = ",".join([f"TEST{i}" for i in range(25)])  # 25 symbols, max is 20
    response = client.get(f"/quotes?symbols={symbols}")
    assert response.status_code == 400
    assert "Too many symbols requested" in response.json()["detail"]

def test_get_multiple_stock_quotes_no_api_key():
    """Test multiple quotes without API key"""
    with patch('main.FINNHUB_API_KEY', None):
        response = client.get("/quotes?symbols=AAPL,GOOGL")
        assert response.status_code == 500
        assert "API key not configured" in response.json()["detail"]

@patch('main.FINNHUB_API_KEY', 'test_api_key')
@patch('httpx.AsyncClient.get')
@pytest.mark.asyncio
async def test_get_company_profile_success(mock_get):
    """Test successful company profile retrieval"""
    mock_response = AsyncMock()
    mock_response.json.return_value = {
        "name": "Apple Inc",
        "country": "US",
        "currency": "USD",
        "exchange": "NASDAQ",
        "finnhubIndustry": "Technology",
        "ticker": "AAPL"
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value.__aenter__.return_value = mock_response
    
    response = client.get("/company/AAPL")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "AAPL"
    assert data["name"] == "Apple Inc"

@patch('main.FINNHUB_API_KEY', 'test_api_key')
@patch('httpx.AsyncClient.get')
@pytest.mark.asyncio
async def test_search_stocks_success(mock_get):
    """Test successful stock search"""
    mock_response = AsyncMock()
    mock_response.json.return_value = {
        "result": [
            {"symbol": "AAPL", "description": "Apple Inc"},
            {"symbol": "AMAT", "description": "Applied Materials Inc"}
        ]
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value.__aenter__.return_value = mock_response
    
    response = client.get("/search?q=Apple")
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "Apple"
    assert len(data["results"]) == 2

if __name__ == "__main__":
    pytest.main([__file__])