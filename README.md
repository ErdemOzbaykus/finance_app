<!-- @format -->

# Finance Stock API

A REST API service built with FastAPI that fetches stock data from Finnhub.io. The service runs in Docker and provides endpoints for real-time stock quotes, company profiles, historical data, market news, and stock search.

## Features

- 🚀 **Real-time Stock Quotes**: Get current stock prices and market data
- 🏢 **Company Profiles**: Fetch detailed company information
- 📈 **Historical Data**: Access historical stock prices and candlestick data
- 📰 **Market News**: Get latest market news by category
- 🔍 **Stock Search**: Search for stocks by symbol or company name
- 🐳 **Docker Support**: Fully containerized with Docker and Docker Compose
- 📚 **Interactive API Documentation**: Automatic Swagger/OpenAPI documentation
- 🔒 **Health Checks**: Built-in health monitoring endpoints

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Finnhub API key (free at [finnhub.io](https://finnhub.io/))

### Setup

1. **Clone or create the project directory**

   ```bash
   mkdir finance_app && cd finance_app
   ```

2. **Get your Finnhub API key**

   - Visit [finnhub.io](https://finnhub.io/)
   - Sign up for a free account
   - Get your API key from the dashboard

3. **Set up environment variables**

   ```bash
   cp .env.example .env
   # Edit .env file and add your Finnhub API key
   ```

4. **Run with Docker Compose**

   ```bash
   docker-compose up --build
   ```

5. **Access the API**
   - API: http://localhost:8000
   - Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

## API Endpoints

### Core Endpoints

| Endpoint            | Method | Description                             |
| ------------------- | ------ | --------------------------------------- |
| `/`                 | GET    | API information and available endpoints |
| `/health`           | GET    | Health check endpoint                   |
| `/quote/{symbol}`   | GET    | Real-time stock quote                   |
| `/quotes`           | GET    | Real-time quotes for multiple stocks    |
| `/company/{symbol}` | GET    | Company profile information             |
| `/candles/{symbol}` | GET    | Historical stock data (candlesticks)    |
| `/news`             | GET    | Market news by category                 |
| `/search`           | GET    | Search for stocks                       |

---

## 📋 Detailed Endpoint Documentation

### 1. **Root Endpoint** - `/`

**Method:** GET  
**Description:** Returns API information and list of available endpoints.

**Example:**

```bash
curl http://localhost:8000/
```

**Response:**

```json
{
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
```

---

### 2. **Health Check** - `/health`

**Method:** GET  
**Description:** Health monitoring endpoint to check if the API is running.

**Example:**

```bash
curl http://localhost:8000/health
```

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2025-10-07T18:32:57.764362"
}
```

---

### 3. **Single Stock Quote** - `/quote/{symbol}`

**Method:** GET  
**Description:** Get real-time stock quote for a single stock symbol.

**Parameters:**

- `symbol` (path parameter): Stock symbol (e.g., AAPL, GOOGL, MSFT)

**Example:**

```bash
curl http://localhost:8000/quote/AAPL
```

**Response:**

```json
{
  "symbol": "AAPL",
  "current_price": 256.055,
  "change": -0.635,
  "percent_change": -0.2474,
  "high": 257.4,
  "low": 255.43,
  "open": 255.72,
  "previous_close": 256.69,
  "timestamp": "2025-10-07T18:32:57.764362"
}
```

**Error Responses:**

- `404`: Stock symbol not found
- `500`: API key not configured
- `503`: Unable to fetch stock data

---

### 4. **Multiple Stock Quotes** - `/quotes`

**Method:** GET  
**Description:** Get real-time stock quotes for multiple companies in a single request.

**Query Parameters:**

- `symbols` (required): Comma-separated stock symbols (e.g., "AAPL,GOOGL,MSFT")
- `max_symbols` (optional): Maximum number of symbols allowed (default: 10, max: 20)

**Example:**

```bash
curl "http://localhost:8000/quotes?symbols=AAPL,GOOGL,MSFT"
```

**Response:**

```json
{
  "requested_symbols": ["AAPL", "GOOGL", "MSFT"],
  "total_requested": 3,
  "successful_quotes": 3,
  "failed_quotes": 0,
  "quotes": [
    {
      "symbol": "AAPL",
      "current_price": 256.055,
      "change": -0.635,
      "percent_change": -0.2474,
      "high": 257.4,
      "low": 255.43,
      "open": 255.72,
      "previous_close": 256.69
    },
    {
      "symbol": "GOOGL",
      "current_price": 246.92,
      "change": -3.51,
      "percent_change": -1.4016,
      "high": 250.44,
      "low": 245.61,
      "open": 249.64,
      "previous_close": 250.43
    }
  ],
  "errors": null,
  "timestamp": "2025-10-07T18:32:57.764362"
}
```

**Features:**

- ⚡ Concurrent processing for fast response times
- 🛡️ Handles invalid symbols gracefully (partial success)
- 🔄 Automatic duplicate removal
- 📊 Detailed success/failure statistics

**Error Responses:**

- `400`: No valid symbols provided or too many symbols
- `500`: API key not configured
- `503`: Unable to fetch stock data

---

### 5. **Company Profile** - `/company/{symbol}`

**Method:** GET  
**Description:** Get detailed company information for a stock symbol.

**Parameters:**

- `symbol` (path parameter): Stock symbol (e.g., AAPL, TSLA, MSFT)

**Example:**

```bash
curl http://localhost:8000/company/AAPL
```

**Response:**

```json
{
  "symbol": "AAPL",
  "name": "Apple Inc",
  "country": "US",
  "currency": "USD",
  "exchange": "NASDAQ NMS - GLOBAL MARKET",
  "industry": "Technology Hardware, Storage & Peripherals",
  "ipo": "1980-12-12",
  "market_cap": 3870000,
  "logo": "https://static2.finnhub.io/file/publicdatany/finnhubimage/stock_logo/AAPL.png",
  "phone": "14089961010",
  "share_outstanding": 15204.1,
  "ticker": "AAPL",
  "weburl": "https://www.apple.com/"
}
```

**Error Responses:**

- `404`: Company profile not found
- `500`: API key not configured
- `503`: Unable to fetch company data

---

### 6. **Historical Data (Candlesticks)** - `/candles/{symbol}`

**Method:** GET  
**Description:** Get historical stock price data in candlestick format.

**Parameters:**

- `symbol` (path parameter): Stock symbol (e.g., AAPL, TSLA, MSFT)

**Query Parameters:**

- `resolution` (optional): Time resolution - `1`, `5`, `15`, `30`, `60`, `D`, `W`, `M` (default: `D`)
- `from_date` (optional): Start date in YYYY-MM-DD format (default: 30 days ago)
- `to_date` (optional): End date in YYYY-MM-DD format (default: today)

**Example:**

```bash
curl "http://localhost:8000/candles/AAPL?resolution=D&from_date=2025-09-01&to_date=2025-10-01"
```

**Response:**

```json
{
  "symbol": "AAPL",
  "resolution": "D",
  "from_date": "2025-09-01",
  "to_date": "2025-10-01",
  "data": [
    {
      "timestamp": 1693526400,
      "date": "2025-09-01",
      "open": 189.84,
      "high": 190.29,
      "low": 188.0,
      "close": 189.7,
      "volume": 43816765
    },
    {
      "timestamp": 1693612800,
      "date": "2025-09-02",
      "open": 189.9,
      "high": 191.95,
      "low": 188.37,
      "close": 189.25,
      "volume": 58953111
    }
  ]
}
```

**Resolution Options:**

- `1`, `5`, `15`, `30`, `60`: Minutes
- `D`: Daily
- `W`: Weekly
- `M`: Monthly

**Error Responses:**

- `400`: Invalid date format or parameters
- `404`: No data found for symbol in date range
- `500`: API key not configured
- `503`: Unable to fetch historical data

---

### 7. **Market News** - `/news`

**Method:** GET  
**Description:** Get latest market news by category.

**Query Parameters:**

- `category` (optional): News category - `general`, `forex`, `crypto`, `merger` (default: `general`)

**Example:**

```bash
curl "http://localhost:8000/news?category=general"
```

**Response:**

```json
{
  "category": "general",
  "news": [
    {
      "category": "company",
      "datetime": 1696680000,
      "headline": "Apple announces new product line",
      "id": 123456789,
      "image": "https://example.com/image.jpg",
      "related": "AAPL",
      "source": "Reuters",
      "summary": "Apple Inc. announced a new product line...",
      "url": "https://example.com/news/apple-announces"
    }
  ],
  "timestamp": "2025-10-07T18:32:57.764362"
}
```

**Categories:**

- `general`: General market news
- `forex`: Foreign exchange news
- `crypto`: Cryptocurrency news
- `merger`: Merger & acquisition news

**Error Responses:**

- `500`: API key not configured
- `503`: Unable to fetch news

---

### 8. **Stock Search** - `/search`

**Method:** GET  
**Description:** Search for stocks by symbol or company name.

**Query Parameters:**

- `q` (required): Search query (symbol or company name)

**Example:**

```bash
curl "http://localhost:8000/search?q=Apple"
```

**Response:**

```json
{
  "query": "Apple",
  "results": [
    {
      "description": "APPLE INC",
      "displaySymbol": "AAPL",
      "symbol": "AAPL",
      "type": "Common Stock"
    },
    {
      "description": "APPLE HOSPITALITY REIT INC",
      "displaySymbol": "APLE",
      "symbol": "APLE",
      "type": "REIT"
    }
  ],
  "timestamp": "2025-10-07T18:32:57.764362"
}
```

**Error Responses:**

- `500`: API key not configured
- `503`: Unable to perform search

---

## 🔧 Usage Examples

### Python Examples

#### Basic Stock Quote

```python
import requests

# Get single stock quote
response = requests.get("http://localhost:8000/quote/AAPL")
if response.status_code == 200:
    data = response.json()
    print(f"{data['symbol']}: ${data['current_price']} ({data['percent_change']:+.2f}%)")
else:
    print("Error:", response.json())
```

#### Multiple Stock Quotes

```python
import requests

# Get multiple stock quotes
symbols = ["AAPL", "GOOGL", "MSFT", "TSLA"]
response = requests.get(
    "http://localhost:8000/quotes",
    params={"symbols": ",".join(symbols)}
)

if response.status_code == 200:
    data = response.json()
    print(f"Successfully fetched {data['successful_quotes']} out of {data['total_requested']} quotes")

    for quote in data['quotes']:
        symbol = quote['symbol']
        price = quote['current_price']
        change = quote['percent_change']
        print(f"  {symbol}: ${price} ({change:+.2f}%)")

    if data['errors']:
        print("Errors:", data['errors'])
else:
    print("Error:", response.json())
```

#### Company Profile and Historical Data

```python
import requests
from datetime import datetime, timedelta

def get_stock_analysis(symbol):
    base_url = "http://localhost:8000"

    # Get company profile
    company_response = requests.get(f"{base_url}/company/{symbol}")
    if company_response.status_code == 200:
        company = company_response.json()
        print(f"Company: {company['name']}")
        print(f"Industry: {company['industry']}")
        print(f"Market Cap: ${company['market_cap']}M")

    # Get current quote
    quote_response = requests.get(f"{base_url}/quote/{symbol}")
    if quote_response.status_code == 200:
        quote = quote_response.json()
        print(f"Current Price: ${quote['current_price']}")
        print(f"Daily Change: {quote['change']} ({quote['percent_change']:+.2f}%)")

    # Get 30-day historical data
    to_date = datetime.now().strftime("%Y-%m-%d")
    from_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    candles_response = requests.get(
        f"{base_url}/candles/{symbol}",
        params={
            "resolution": "D",
            "from_date": from_date,
            "to_date": to_date
        }
    )

    if candles_response.status_code == 200:
        candles = candles_response.json()
        data_points = candles['data']
        if data_points:
            latest = data_points[-1]
            oldest = data_points[0]
            change_30d = ((latest['close'] - oldest['close']) / oldest['close']) * 100
            print(f"30-day performance: {change_30d:+.2f}%")

# Usage
get_stock_analysis("AAPL")
```

#### Market News and Search

```python
import requests

def get_market_overview():
    base_url = "http://localhost:8000"

    # Get general market news
    news_response = requests.get(f"{base_url}/news?category=general")
    if news_response.status_code == 200:
        news_data = news_response.json()
        print("📰 Latest Market News:")
        for article in news_data['news'][:3]:  # Show first 3 articles
            print(f"  • {article['headline']}")
            print(f"    Source: {article['source']}")

    # Search for tech stocks
    search_response = requests.get(
        f"{base_url}/search",
        params={"q": "technology"}
    )
    if search_response.status_code == 200:
        search_data = search_response.json()
        print(f"\n🔍 Technology stocks found: {len(search_data['results'])}")
        for stock in search_data['results'][:5]:  # Show first 5
            print(f"  {stock['symbol']}: {stock['description']}")

get_market_overview()
```

### JavaScript/Node.js Examples

#### Async/Await Pattern

```javascript
const axios = require("axios");

const API_BASE = "http://localhost:8000";

async function getStockData(symbol) {
  try {
    // Get quote and company data in parallel
    const [quoteResponse, companyResponse] = await Promise.all([
      axios.get(`${API_BASE}/quote/${symbol}`),
      axios.get(`${API_BASE}/company/${symbol}`),
    ]);

    const quote = quoteResponse.data;
    const company = companyResponse.data;

    return {
      symbol: quote.symbol,
      name: company.name,
      price: quote.current_price,
      change: quote.percent_change,
      industry: company.industry,
      marketCap: company.market_cap,
    };
  } catch (error) {
    console.error(`Error fetching data for ${symbol}:`, error.message);
    return null;
  }
}

async function getPortfolioData(symbols) {
  try {
    // Get multiple quotes efficiently
    const quotesResponse = await axios.get(`${API_BASE}/quotes`, {
      params: { symbols: symbols.join(",") },
    });

    const { quotes, errors } = quotesResponse.data;

    console.log("Portfolio Summary:");
    quotes.forEach((quote) => {
      console.log(
        `${quote.symbol}: $${quote.current_price} (${
          quote.percent_change > 0 ? "+" : ""
        }${quote.percent_change.toFixed(2)}%)`
      );
    });

    if (errors && errors.length > 0) {
      console.log("Errors:", errors);
    }

    return quotes;
  } catch (error) {
    console.error("Error fetching portfolio data:", error.message);
    return [];
  }
}

// Usage
(async () => {
  const portfolio = ["AAPL", "GOOGL", "MSFT", "TSLA"];

  // Get detailed data for one stock
  const appleData = await getStockData("AAPL");
  console.log("Apple Data:", appleData);

  // Get portfolio overview
  await getPortfolioData(portfolio);
})();
```

#### React Hook Example

```javascript
import { useState, useEffect } from "react";

function useStockQuotes(symbols) {
  const [quotes, setQuotes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchQuotes() {
      if (!symbols || symbols.length === 0) return;

      setLoading(true);
      setError(null);

      try {
        const response = await fetch(
          `http://localhost:8000/quotes?symbols=${symbols.join(",")}`
        );

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        setQuotes(data.quotes);

        if (data.errors && data.errors.length > 0) {
          setError(data.errors.join(", "));
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    fetchQuotes();

    // Refresh every 30 seconds
    const interval = setInterval(fetchQuotes, 30000);
    return () => clearInterval(interval);
  }, [symbols]);

  return { quotes, loading, error };
}

// Usage in component
function StockDashboard() {
  const { quotes, loading, error } = useStockQuotes(["AAPL", "GOOGL", "MSFT"]);

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <div>
      <h2>Stock Dashboard</h2>
      {quotes.map((quote) => (
        <div key={quote.symbol} className="stock-card">
          <h3>{quote.symbol}</h3>
          <p>${quote.current_price}</p>
          <p className={quote.percent_change >= 0 ? "positive" : "negative"}>
            {quote.percent_change >= 0 ? "+" : ""}
            {quote.percent_change.toFixed(2)}%
          </p>
        </div>
      ))}
    </div>
  );
}
```

### cURL Command Examples

#### Basic Commands

```bash
# Health check
curl http://localhost:8000/health

# Single quote
curl http://localhost:8000/quote/AAPL

# Multiple quotes
curl "http://localhost:8000/quotes?symbols=AAPL,GOOGL,MSFT"

# Company profile
curl http://localhost:8000/company/TSLA

# Historical data (last 7 days)
curl "http://localhost:8000/candles/AAPL?resolution=D&from_date=2025-09-30&to_date=2025-10-07"

# Market news
curl "http://localhost:8000/news?category=general"

# Search stocks
curl "http://localhost:8000/search?q=Apple"
```

#### Advanced Commands with JSON Processing

```bash
# Get multiple quotes and format nicely
curl -s "http://localhost:8000/quotes?symbols=AAPL,GOOGL,MSFT" | \
  jq '.quotes[] | "\(.symbol): $\(.current_price) (\(.percent_change)%)"'

# Get company info and extract key fields
curl -s "http://localhost:8000/company/AAPL" | \
  jq '{name: .name, industry: .industry, market_cap: .market_cap}'

# Get historical data and calculate average price
curl -s "http://localhost:8000/candles/AAPL?resolution=D&from_date=2025-09-01" | \
  jq '.data | map(.close) | add / length'
```

### Error Handling Best Practices

#### Python with Retry Logic

```python
import requests
import time
from typing import Optional, Dict, Any

def get_stock_quote_with_retry(symbol: str, max_retries: int = 3) -> Optional[Dict[Any, Any]]:
    """Get stock quote with retry logic and error handling."""

    for attempt in range(max_retries):
        try:
            response = requests.get(
                f"http://localhost:8000/quote/{symbol}",
                timeout=10
            )

            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                print(f"Stock symbol '{symbol}' not found")
                return None
            elif response.status_code == 500:
                print("API configuration error")
                return None
            elif response.status_code == 503:
                print(f"Service unavailable, retrying... (attempt {attempt + 1})")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                return None
            else:
                print(f"Unexpected status code: {response.status_code}")
                return None

        except requests.exceptions.Timeout:
            print(f"Request timeout, retrying... (attempt {attempt + 1})")
            if attempt < max_retries - 1:
                time.sleep(1)
                continue
            return None
        except requests.exceptions.ConnectionError:
            print("Connection error - make sure the API is running")
            return None
        except Exception as e:
            print(f"Unexpected error: {e}")
            return None

    return None

# Usage
quote = get_stock_quote_with_retry("AAPL")
if quote:
    print(f"AAPL: ${quote['current_price']}")
else:
    print("Failed to get quote after retries")
```

### Interactive API Testing

You can use the built-in examples script for interactive testing:

```bash
# Run interactive mode
python examples.py interactive

# Available commands in interactive mode:
# quote AAPL              - Get single quote
# quotes AAPL,GOOGL,MSFT  - Get multiple quotes
# company TSLA             - Get company profile
# history MSFT             - Get historical data
# search Apple             - Search stocks
# news general             - Get market news
# demo                     - Run full demo
# quit                     - Exit

# Or run the full demo
python examples.py demo
```

## Development

### Local Development (without Docker)

1. **Install Python dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables**

   ```bash
   export FINNHUB_API_KEY=your_api_key_here
   ```

3. **Run the development server**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

### Docker Development

```bash
# Build the image
docker build -t finance-api .

# Run the container
docker run -p 8000:8000 -e FINNHUB_API_KEY=your_api_key_here finance-api
```

## Configuration

### Environment Variables

| Variable          | Description          | Required | Default |
| ----------------- | -------------------- | -------- | ------- |
| `FINNHUB_API_KEY` | Your Finnhub API key | Yes      | -       |

### API Parameters

#### Stock Candles Resolution Options

- `1` - 1 minute
- `5` - 5 minutes
- `15` - 15 minutes
- `30` - 30 minutes
- `60` - 1 hour
- `D` - Daily
- `W` - Weekly
- `M` - Monthly

#### News Categories

- `general` - General market news
- `forex` - Forex news
- `crypto` - Cryptocurrency news
- `merger` - Merger & acquisition news

## API Documentation

The API includes automatic interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Error Handling

The API includes comprehensive error handling:

- **400**: Bad Request (invalid parameters)
- **404**: Not Found (symbol not found)
- **500**: Internal Server Error (API key not configured)
- **503**: Service Unavailable (Finnhub API unavailable)

## Rate Limits

Free Finnhub accounts have rate limits:

- 60 API calls/minute
- 250 API calls/day

Consider upgrading to a paid plan for production use.

## Production Deployment

### Docker Compose (Recommended)

```yaml
version: "3.8"

services:
  finance-api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - FINNHUB_API_KEY=${FINNHUB_API_KEY}
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### Security Considerations

- Keep your Finnhub API key secure and never commit it to version control
- Use HTTPS in production
- Consider implementing rate limiting
- Use a reverse proxy (nginx, Traefik) for production deployments
- Monitor API usage and costs

## Monitoring

The service includes health check endpoints and logging:

```bash
# Check service health
curl http://localhost:8000/health

# View logs
docker-compose logs -f finance-api
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:

- Check the [Finnhub API documentation](https://finnhub.io/docs/api)
- Review the interactive API docs at `/docs`
- Check Docker logs for debugging

## Acknowledgments

- [Finnhub.io](https://finnhub.io/) for providing the stock market data API
- [FastAPI](https://fastapi.tiangolo.com/) for the excellent web framework
- [Docker](https://www.docker.com/) for containerization
