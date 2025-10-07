from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
import httpx
import os
from dotenv import load_dotenv
from typing import Optional, List
import logging
from datetime import datetime, timedelta
import asyncio

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Finance Stock API",
    description="A REST API service to fetch stock data from Finnhub",
    version="1.0.0"
)

# Finnhub API configuration
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")
FINNHUB_BASE_URL = "https://finnhub.io/api/v1"

if not FINNHUB_API_KEY:
    logger.warning("FINNHUB_API_KEY not found in environment variables")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Finance Stock API",
        "version": "1.0.0",
        "documentation": "/docs",
        "endpoints": {
            "/quote/{symbol}": "Get real-time quote for a stock symbol",
            "/quotes": "Get real-time quotes for multiple stock symbols",
            "/company/{symbol}": "Get company profile",
            "/candles/{symbol}": "Get historical stock data",
            "/news": "Get market news",
            "/search": "Search for stocks"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/quote/{symbol}")
async def get_stock_quote(symbol: str):
    """
    Get real-time stock quote for a given symbol
    
    Args:
        symbol: Stock symbol (e.g., AAPL, TSLA, MSFT)
    
    Returns:
        Real-time stock quote data
    """
    if not FINNHUB_API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured")
    
    url = f"{FINNHUB_BASE_URL}/quote"
    params = {
        "symbol": symbol.upper(),
        "token": FINNHUB_API_KEY
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            
            if not data or data.get("c") == 0:
                raise HTTPException(status_code=404, detail=f"Stock symbol '{symbol}' not found")
            
            return {
                "symbol": symbol.upper(),
                "current_price": data.get("c"),
                "change": data.get("d"),
                "percent_change": data.get("dp"),
                "high": data.get("h"),
                "low": data.get("l"),
                "open": data.get("o"),
                "previous_close": data.get("pc"),
                "timestamp": datetime.utcnow().isoformat()
            }
    except httpx.RequestError as e:
        logger.error(f"Error fetching quote for {symbol}: {e}")
        raise HTTPException(status_code=503, detail="Unable to fetch stock data")
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error for {symbol}: {e}")
        raise HTTPException(status_code=e.response.status_code, detail="API request failed")

@app.get("/quotes")
async def get_multiple_stock_quotes(
    symbols: str = Query(..., description="Comma-separated stock symbols (e.g., AAPL,GOOGL,MSFT)", example="AAPL,GOOGL,MSFT"),
    max_symbols: int = Query(10, description="Maximum number of symbols allowed", le=20)
):
    """
    Get real-time stock quotes for multiple symbols
    
    Args:
        symbols: Comma-separated stock symbols (e.g., AAPL,GOOGL,MSFT)
        max_symbols: Maximum number of symbols to process (default: 10, max: 20)
    
    Returns:
        Real-time stock quote data for multiple symbols
    """
    if not FINNHUB_API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured")
    
    # Parse and validate symbols
    symbol_list = [s.strip().upper() for s in symbols.split(",") if s.strip()]
    
    if not symbol_list:
        raise HTTPException(status_code=400, detail="No valid symbols provided")
    
    if len(symbol_list) > max_symbols:
        raise HTTPException(
            status_code=400, 
            detail=f"Too many symbols requested. Maximum allowed: {max_symbols}, provided: {len(symbol_list)}"
        )
    
    # Remove duplicates while preserving order
    seen = set()
    unique_symbols = []
    for symbol in symbol_list:
        if symbol not in seen:
            seen.add(symbol)
            unique_symbols.append(symbol)
    
    async def fetch_quote(client: httpx.AsyncClient, symbol: str):
        """Fetch quote for a single symbol"""
        url = f"{FINNHUB_BASE_URL}/quote"
        params = {
            "symbol": symbol,
            "token": FINNHUB_API_KEY
        }
        
        try:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            
            if not data or data.get("c") == 0:
                return {
                    "symbol": symbol,
                    "error": f"Symbol '{symbol}' not found",
                    "success": False
                }
            
            return {
                "symbol": symbol,
                "current_price": data.get("c"),
                "change": data.get("d"),
                "percent_change": data.get("dp"),
                "high": data.get("h"),
                "low": data.get("l"),
                "open": data.get("o"),
                "previous_close": data.get("pc"),
                "success": True
            }
        except httpx.RequestError as e:
            logger.error(f"Error fetching quote for {symbol}: {e}")
            return {
                "symbol": symbol,
                "error": f"Request error: {str(e)}",
                "success": False
            }
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error for {symbol}: {e}")
            return {
                "symbol": symbol,
                "error": f"HTTP error: {e.response.status_code}",
                "success": False
            }
    
    try:
        async with httpx.AsyncClient() as client:
            # Fetch all quotes concurrently
            tasks = [fetch_quote(client, symbol) for symbol in unique_symbols]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            quotes = []
            errors = []
            
            for result in results:
                if isinstance(result, Exception):
                    errors.append(f"Unexpected error: {str(result)}")
                elif isinstance(result, dict):
                    if result.get("success"):
                        quotes.append({k: v for k, v in result.items() if k != "success"})
                    else:
                        errors.append(result.get("error", "Unknown error"))
                else:
                    errors.append("Invalid result format")
            
            return {
                "requested_symbols": unique_symbols,
                "total_requested": len(unique_symbols),
                "successful_quotes": len(quotes),
                "failed_quotes": len(errors),
                "quotes": quotes,
                "errors": errors if errors else None,
                "timestamp": datetime.utcnow().isoformat()
            }
            
    except Exception as e:
        logger.error(f"Error fetching multiple quotes: {e}")
        raise HTTPException(status_code=503, detail="Unable to fetch stock data")

@app.get("/company/{symbol}")
async def get_company_profile(symbol: str):
    """
    Get company profile for a given symbol
    
    Args:
        symbol: Stock symbol (e.g., AAPL, TSLA, MSFT)
    
    Returns:
        Company profile information
    """
    if not FINNHUB_API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured")
    
    url = f"{FINNHUB_BASE_URL}/stock/profile2"
    params = {
        "symbol": symbol.upper(),
        "token": FINNHUB_API_KEY
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            
            if not data:
                raise HTTPException(status_code=404, detail=f"Company profile for '{symbol}' not found")
            
            return {
                "symbol": symbol.upper(),
                "name": data.get("name"),
                "country": data.get("country"),
                "currency": data.get("currency"),
                "exchange": data.get("exchange"),
                "industry": data.get("finnhubIndustry"),
                "ipo": data.get("ipo"),
                "market_cap": data.get("marketCapitalization"),
                "logo": data.get("logo"),
                "phone": data.get("phone"),
                "share_outstanding": data.get("shareOutstanding"),
                "ticker": data.get("ticker"),
                "weburl": data.get("weburl")
            }
    except httpx.RequestError as e:
        logger.error(f"Error fetching company profile for {symbol}: {e}")
        raise HTTPException(status_code=503, detail="Unable to fetch company data")
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error for {symbol}: {e}")
        raise HTTPException(status_code=e.response.status_code, detail="API request failed")

@app.get("/candles/{symbol}")
async def get_stock_candles(
    symbol: str,
    resolution: str = Query("D", description="Resolution: 1, 5, 15, 30, 60, D, W, M"),
    from_date: Optional[str] = Query(None, description="From date (YYYY-MM-DD)"),
    to_date: Optional[str] = Query(None, description="To date (YYYY-MM-DD)")
):
    """
    Get historical stock data (candlesticks)
    
    Args:
        symbol: Stock symbol (e.g., AAPL, TSLA, MSFT)
        resolution: Resolution (1, 5, 15, 30, 60, D, W, M)
        from_date: Start date (YYYY-MM-DD). Defaults to 30 days ago
        to_date: End date (YYYY-MM-DD). Defaults to today
    
    Returns:
        Historical stock data
    """
    if not FINNHUB_API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured")
    
    # Set default dates if not provided
    if not to_date:
        to_date = datetime.now().strftime("%Y-%m-%d")
    if not from_date:
        from_datetime = datetime.now() - timedelta(days=30)
        from_date = from_datetime.strftime("%Y-%m-%d")
    
    # Convert dates to timestamps
    try:
        from_timestamp = int(datetime.strptime(from_date, "%Y-%m-%d").timestamp())
        to_timestamp = int(datetime.strptime(to_date, "%Y-%m-%d").timestamp())
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    url = f"{FINNHUB_BASE_URL}/stock/candle"
    params = {
        "symbol": symbol.upper(),
        "resolution": resolution,
        "from": from_timestamp,
        "to": to_timestamp,
        "token": FINNHUB_API_KEY
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=15.0)
            response.raise_for_status()
            data = response.json()
            
            if data.get("s") == "no_data":
                raise HTTPException(status_code=404, detail=f"No data found for '{symbol}' in the specified date range")
            
            if data.get("s") != "ok":
                raise HTTPException(status_code=400, detail="Invalid request or symbol")
            
            # Format the response
            candles = []
            for i in range(len(data.get("t", []))):
                candles.append({
                    "timestamp": data["t"][i],
                    "date": datetime.fromtimestamp(data["t"][i]).strftime("%Y-%m-%d"),
                    "open": data["o"][i],
                    "high": data["h"][i],
                    "low": data["l"][i],
                    "close": data["c"][i],
                    "volume": data["v"][i]
                })
            
            return {
                "symbol": symbol.upper(),
                "resolution": resolution,
                "from_date": from_date,
                "to_date": to_date,
                "data": candles
            }
    except httpx.RequestError as e:
        logger.error(f"Error fetching candles for {symbol}: {e}")
        raise HTTPException(status_code=503, detail="Unable to fetch historical data")
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error for {symbol}: {e}")
        raise HTTPException(status_code=e.response.status_code, detail="API request failed")

@app.get("/news")
async def get_market_news(category: str = Query("general", description="News category")):
    """
    Get market news
    
    Args:
        category: News category (general, forex, crypto, merger)
    
    Returns:
        Market news articles
    """
    if not FINNHUB_API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured")
    
    url = f"{FINNHUB_BASE_URL}/news"
    params = {
        "category": category,
        "token": FINNHUB_API_KEY
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            
            return {
                "category": category,
                "news": data[:10],  # Limit to 10 articles
                "timestamp": datetime.utcnow().isoformat()
            }
    except httpx.RequestError as e:
        logger.error(f"Error fetching news: {e}")
        raise HTTPException(status_code=503, detail="Unable to fetch news")
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error for news: {e}")
        raise HTTPException(status_code=e.response.status_code, detail="API request failed")

@app.get("/search")
async def search_stocks(q: str = Query(..., description="Search query")):
    """
    Search for stocks by symbol or company name
    
    Args:
        q: Search query (symbol or company name)
    
    Returns:
        Search results
    """
    if not FINNHUB_API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured")
    
    url = f"{FINNHUB_BASE_URL}/search"
    params = {
        "q": q,
        "token": FINNHUB_API_KEY
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            
            return {
                "query": q,
                "results": data.get("result", [])[:20],  # Limit to 20 results
                "timestamp": datetime.utcnow().isoformat()
            }
    except httpx.RequestError as e:
        logger.error(f"Error searching for '{q}': {e}")
        raise HTTPException(status_code=503, detail="Unable to perform search")
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error for search '{q}': {e}")
        raise HTTPException(status_code=e.response.status_code, detail="API request failed")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)