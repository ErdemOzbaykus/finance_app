#!/usr/bin/env python3
"""
Example usage of the Finance Stock API

This script demonstrates how to interact with the Finance API
to fetch stock data, company information, and market news.

Requirements:
- requests library: pip install requests
- API running on localhost:8000
"""

import requests
import json
from datetime import datetime, timedelta
import time

# API base URL
BASE_URL = "http://localhost:8000"

def test_api_health():
    """Test if the API is running and healthy"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ API is healthy and running")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
    except requests.RequestException as e:
        print(f"❌ Cannot connect to API: {e}")
        return False

def get_stock_quote(symbol):
    """Get real-time stock quote"""
    print(f"\n📈 Getting quote for {symbol}...")
    try:
        response = requests.get(f"{BASE_URL}/quote/{symbol}")
        if response.status_code == 200:
            data = response.json()
            print(f"Current Price: ${data['current_price']}")
            print(f"Change: ${data['change']} ({data['percent_change']}%)")
            print(f"High: ${data['high']}, Low: ${data['low']}")
            return data
        else:
            print(f"❌ Error: {response.status_code} - {response.json().get('detail', 'Unknown error')}")
            return None
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")
        return None

def get_multiple_stock_quotes(symbols):
    """Get real-time stock quotes for multiple symbols"""
    symbols_str = ",".join(symbols) if isinstance(symbols, list) else symbols
    print(f"\n📈 Getting quotes for multiple stocks: {symbols_str}...")
    try:
        params = {"symbols": symbols_str}
        response = requests.get(f"{BASE_URL}/quotes", params=params)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Successfully retrieved {data['successful_quotes']} out of {data['total_requested']} quotes")
            
            # Display successful quotes
            for quote in data['quotes']:
                symbol = quote['symbol']
                price = quote['current_price']
                change = quote['change']
                percent_change = quote['percent_change']
                print(f"  {symbol}: ${price} ({change:+.2f}, {percent_change:+.2f}%)")
            
            # Display errors if any
            if data.get('errors'):
                print("\n❌ Errors:")
                for error in data['errors']:
                    print(f"  - {error}")
            
            return data
        else:
            print(f"❌ Error: {response.status_code} - {response.json().get('detail', 'Unknown error')}")
            return None
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")
        return None

def get_company_profile(symbol):
    """Get company profile information"""
    print(f"\n🏢 Getting company profile for {symbol}...")
    try:
        response = requests.get(f"{BASE_URL}/company/{symbol}")
        if response.status_code == 200:
            data = response.json()
            print(f"Company: {data.get('name', 'N/A')}")
            print(f"Country: {data.get('country', 'N/A')}")
            print(f"Exchange: {data.get('exchange', 'N/A')}")
            print(f"Industry: {data.get('industry', 'N/A')}")
            print(f"Market Cap: {data.get('market_cap', 'N/A')}")
            return data
        else:
            print(f"❌ Error: {response.status_code} - {response.json().get('detail', 'Unknown error')}")
            return None
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")
        return None

def get_historical_data(symbol, days=30):
    """Get historical stock data"""
    print(f"\n📊 Getting {days} days of historical data for {symbol}...")
    
    # Calculate dates
    to_date = datetime.now().strftime("%Y-%m-%d")
    from_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    
    try:
        params = {
            "resolution": "D",
            "from_date": from_date,
            "to_date": to_date
        }
        response = requests.get(f"{BASE_URL}/candles/{symbol}", params=params)
        if response.status_code == 200:
            data = response.json()
            candles = data['data']
            print(f"Retrieved {len(candles)} data points")
            if candles:
                print(f"Date range: {candles[0]['date']} to {candles[-1]['date']}")
                print(f"Latest close: ${candles[-1]['close']}")
            return data
        else:
            print(f"❌ Error: {response.status_code} - {response.json().get('detail', 'Unknown error')}")
            return None
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")
        return None

def search_stocks(query):
    """Search for stocks"""
    print(f"\n🔍 Searching for stocks matching '{query}'...")
    try:
        params = {"q": query}
        response = requests.get(f"{BASE_URL}/search", params=params)
        if response.status_code == 200:
            data = response.json()
            results = data['results']
            print(f"Found {len(results)} results:")
            for i, result in enumerate(results[:5], 1):  # Show first 5 results
                print(f"  {i}. {result['symbol']} - {result['description']}")
            return data
        else:
            print(f"❌ Error: {response.status_code} - {response.json().get('detail', 'Unknown error')}")
            return None
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")
        return None

def get_market_news(category="general"):
    """Get market news"""
    print(f"\n📰 Getting {category} market news...")
    try:
        params = {"category": category}
        response = requests.get(f"{BASE_URL}/news", params=params)
        if response.status_code == 200:
            data = response.json()
            news = data['news']
            print(f"Found {len(news)} news articles:")
            for i, article in enumerate(news[:3], 1):  # Show first 3 articles
                print(f"  {i}. {article['headline']}")
                print(f"     Source: {article['source']} | {article['datetime']}")
            return data
        else:
            print(f"❌ Error: {response.status_code} - {response.json().get('detail', 'Unknown error')}")
            return None
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")
        return None

def run_demo():
    """Run a complete demo of the API"""
    print("🚀 Finance Stock API Demo")
    print("=" * 50)
    
    # Test API health
    if not test_api_health():
        print("Please make sure the API is running with: docker-compose up")
        return
    
    # Demo stocks
    demo_stocks = ["AAPL", "GOOGL", "MSFT", "TSLA"]
    
    print(f"\n📋 Demo will test with stocks: {', '.join(demo_stocks)}")
    
    # Test multiple quotes first
    get_multiple_stock_quotes(demo_stocks)
    time.sleep(2)  # Rate limiting
    
    # Test individual stock (first one)
    symbol = demo_stocks[0]
    # Get quote
    quote_data = get_stock_quote(symbol)
    time.sleep(1)  # Rate limiting
    
    # Get company profile
    company_data = get_company_profile(symbol)
    time.sleep(1)
    
    # Get historical data for one stock
    get_historical_data(symbol, days=7)
    time.sleep(1)
    
    # Search for stocks
    search_stocks("Apple")
    time.sleep(1)
    
    # Get news
    get_market_news("general")
    
    print("\n✅ Demo completed!")
    print("🔗 View interactive API docs at: http://localhost:8000/docs")

def interactive_mode():
    """Interactive mode to test specific endpoints"""
    print("\n🎯 Interactive Mode")
    print("Available commands:")
    print("  quote <SYMBOL>       - Get stock quote")
    print("  quotes <SYM1,SYM2>   - Get multiple stock quotes")
    print("  company <SYMBOL>     - Get company profile")
    print("  history <SYMBOL>     - Get historical data")
    print("  search <QUERY>       - Search stocks")
    print("  news [CATEGORY]      - Get market news")
    print("  demo                 - Run full demo")
    print("  quit                 - Exit")
    
    while True:
        try:
            command = input("\n> ").strip().split()
            if not command:
                continue
                
            action = command[0].lower()
            
            if action == "quit":
                break
            elif action == "demo":
                run_demo()
            elif action == "quote" and len(command) > 1:
                get_stock_quote(command[1].upper())
            elif action == "quotes" and len(command) > 1:
                symbols = command[1].upper().split(",")
                get_multiple_stock_quotes(symbols)
            elif action == "company" and len(command) > 1:
                get_company_profile(command[1].upper())
            elif action == "history" and len(command) > 1:
                get_historical_data(command[1].upper())
            elif action == "search" and len(command) > 1:
                search_stocks(" ".join(command[1:]))
            elif action == "news":
                category = command[1] if len(command) > 1 else "general"
                get_market_news(category)
            else:
                print("❌ Invalid command or missing parameters")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        run_demo()
    elif len(sys.argv) > 1 and sys.argv[1] == "interactive":
        if test_api_health():
            interactive_mode()
    else:
        print("Finance Stock API Example Usage")
        print("\nUsage:")
        print("  python examples.py demo        - Run full demo")
        print("  python examples.py interactive - Interactive mode")
        print("\nMake sure the API is running first:")
        print("  docker-compose up")
        
        # Run a quick test
        test_api_health()