<!-- @format -->

# Multiple Stock Quotes API Endpoint

## Overview

The `/quotes` endpoint allows you to fetch real-time stock quotes for multiple companies in a single API call. This is more efficient than making individual calls for each stock symbol.

## Endpoint

```
GET /quotes
```

## Parameters

- **symbols** (required): Comma-separated stock symbols (e.g., "AAPL,GOOGL,MSFT")
- **max_symbols** (optional): Maximum number of symbols allowed (default: 10, max: 20)

## Example Requests

### Basic Usage

```bash
curl "http://localhost:8000/quotes?symbols=AAPL,GOOGL,MSFT"
```

### With Custom Max Symbols

```bash
curl "http://localhost:8000/quotes?symbols=AAPL,GOOGL,MSFT,TSLA&max_symbols=15"
```

## Response Format

### Successful Response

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
    },
    {
      "symbol": "MSFT",
      "current_price": 522.32,
      "change": -6.25,
      "percent_change": -1.1824,
      "high": 529.8,
      "low": 521.44,
      "open": 527.01,
      "previous_close": 528.57
    }
  ],
  "errors": null,
  "timestamp": "2025-10-07T18:32:57.764362"
}
```

### Response with Errors

```json
{
  "requested_symbols": ["AAPL", "INVALID", "MSFT"],
  "total_requested": 3,
  "successful_quotes": 2,
  "failed_quotes": 1,
  "quotes": [
    {
      "symbol": "AAPL",
      "current_price": 256.07,
      "change": -0.62,
      "percent_change": -0.2415,
      "high": 257.4,
      "low": 255.43,
      "open": 255.72,
      "previous_close": 256.69
    },
    {
      "symbol": "MSFT",
      "current_price": 522.5,
      "change": -6.07,
      "percent_change": -1.1484,
      "high": 529.8,
      "low": 521.44,
      "open": 527.01,
      "previous_close": 528.57
    }
  ],
  "errors": ["Symbol 'INVALID' not found"],
  "timestamp": "2025-10-07T18:34:10.823731"
}
```

## Features

### Concurrent Processing

- All stock quotes are fetched concurrently using async HTTP requests
- Significantly faster than making sequential individual requests
- Efficient use of API rate limits

### Error Handling

- Invalid symbols are handled gracefully
- Partial failures don't affect successful quotes
- Clear error reporting for failed symbols

### Rate Limiting Protection

- Maximum symbols limit prevents excessive API calls
- Configurable limits (default: 10, max: 20)
- Duplicate symbol detection and removal

### Input Validation

- Symbols are automatically converted to uppercase
- Empty or whitespace-only symbols are filtered out
- Duplicate symbols are removed while preserving order

## Error Responses

### 400 Bad Request

```json
{
  "detail": "No valid symbols provided"
}
```

```json
{
  "detail": "Too many symbols requested. Maximum allowed: 10, provided: 15"
}
```

### 500 Internal Server Error

```json
{
  "detail": "API key not configured"
}
```

### 503 Service Unavailable

```json
{
  "detail": "Unable to fetch stock data"
}
```

## Usage Tips

1. **Batch Requests**: Use this endpoint when you need quotes for multiple stocks to reduce API calls
2. **Error Handling**: Always check the `errors` field and `failed_quotes` count
3. **Rate Limits**: Respect Finnhub's rate limits by limiting concurrent requests
4. **Symbol Validation**: Invalid symbols won't stop the entire request - check individual results

## Python Example

```python
import requests

# Get quotes for multiple stocks
response = requests.get(
    "http://localhost:8000/quotes",
    params={"symbols": "AAPL,GOOGL,MSFT,TSLA"}
)

if response.status_code == 200:
    data = response.json()
    print(f"Successfully fetched {data['successful_quotes']} quotes")

    for quote in data['quotes']:
        symbol = quote['symbol']
        price = quote['current_price']
        change = quote['percent_change']
        print(f"{symbol}: ${price} ({change:+.2f}%)")

    if data['errors']:
        print("Errors:", data['errors'])
else:
    print("Error:", response.json())
```

## JavaScript Example

```javascript
async function getMultipleQuotes(symbols) {
    try {
        const response = await fetch(
            `http://localhost:8000/quotes?symbols=${symbols.join(',')}`
        );

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();

        console.log(`Successfully fetched ${data.successful_quotes} quotes`);

        data.quotes.forEach(quote => {
            console.log(`${quote.symbol}: $${quote.current_price} (${quote.percent_change:+.2f}%)`);
        });

        if (data.errors) {
            console.log('Errors:', data.errors);
        }

        return data;
    } catch (error) {
        console.error('Failed to fetch quotes:', error);
    }
}

// Usage
getMultipleQuotes(['AAPL', 'GOOGL', 'MSFT', 'TSLA']);
```
