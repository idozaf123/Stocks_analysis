# API Integration Guide

Complete guide for integrating with stock market data providers and using the platform APIs.

## Table of Contents
1. [Data Provider Setup](#data-provider-setup)
2. [API Endpoint Reference](#api-endpoint-reference)
3. [Usage Examples](#usage-examples)
4. [Rate Limiting](#rate-limiting)
5. [Error Handling](#error-handling)

## Data Provider Setup

### Alpha Vantage

**Recommended for:** Fundamental data, company overviews, financial statements

#### Getting Started
1. Sign up at https://www.alphavantage.co/support/#api-key
2. Free tier includes:
   - 25 API requests per day
   - 5 API requests per minute
3. Premium tiers starting at $49.99/month

#### Configuration
```bash
# Add to .env file
ALPHA_VANTAGE_API_KEY=your_api_key_here
```

#### Sample API Calls

**Get Stock Quote:**
```bash
curl 'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol=NVDA&apikey=YOUR_API_KEY'
```

**Get Company Overview:**
```bash
curl 'https://www.alphavantage.co/query?function=OVERVIEW&symbol=NVDA&apikey=YOUR_API_KEY'
```

**Get Income Statement:**
```bash
curl 'https://www.alphavantage.co/query?function=INCOME_STATEMENT&symbol=NVDA&apikey=YOUR_API_KEY'
```

#### Response Example
```json
{
  "Global Quote": {
    "01. symbol": "NVDA",
    "02. open": "495.00",
    "03. high": "505.50",
    "04. low": "493.25",
    "05. price": "502.30",
    "06. volume": "45000000",
    "07. latest trading day": "2024-01-15",
    "08. previous close": "490.00",
    "09. change": "12.30",
    "10. change percent": "2.51%"
  }
}
```

### Polygon.io

**Recommended for:** Real-time price data, historical data, WebSocket streaming

#### Getting Started
1. Sign up at https://polygon.io/
2. Pricing:
   - Starter: $29/month (unlimited historical data)
   - Developer: $99/month (includes real-time)
   - Advanced: $199/month (full market data)

#### Configuration
```bash
# Add to .env file
POLYGON_API_KEY=your_api_key_here
```

#### Sample API Calls

**Get Aggregates (Bars):**
```bash
curl 'https://api.polygon.io/v2/aggs/ticker/NVDA/range/1/day/2024-01-01/2024-01-15?apiKey=YOUR_API_KEY'
```

**Get Last Trade:**
```bash
curl 'https://api.polygon.io/v2/last/trade/NVDA?apiKey=YOUR_API_KEY'
```

**Get Ticker Details:**
```bash
curl 'https://api.polygon.io/v3/reference/tickers/NVDA?apiKey=YOUR_API_KEY'
```

#### Response Example
```json
{
  "status": "OK",
  "resultsCount": 5,
  "results": [
    {
      "v": 45000000,
      "vw": 500.25,
      "o": 495.00,
      "c": 502.30,
      "h": 505.50,
      "l": 493.25,
      "t": 1705363200000,
      "n": 450000
    }
  ]
}
```

#### WebSocket Streaming

**Stocks Channel:**
```javascript
const ws = new WebSocket('wss://socket.polygon.io/stocks');

ws.onopen = () => {
  ws.send(JSON.stringify({
    action: 'auth',
    params: 'YOUR_API_KEY'
  }));

  ws.send(JSON.stringify({
    action: 'subscribe',
    params: 'T.NVDA'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Trade:', data);
};
```

### Yahoo Finance (yfinance)

**Recommended for:** Development, testing, fallback data source

#### Getting Started
- No API key required
- Unofficial API, use as fallback
- Rate limits apply (approximately 2000 requests/hour)

#### Python Usage
```python
import yfinance as yf

# Get stock data
nvda = yf.Ticker("NVDA")

# Historical data
hist = nvda.history(period="1mo")

# Company info
info = nvda.info

# Financial statements
financials = nvda.financials
balance_sheet = nvda.balance_sheet
cashflow = nvda.cashflow
```

### IEX Cloud

**Recommended for:** Cost-effective alternative with good feature set

#### Getting Started
1. Sign up at https://iexcloud.io/
2. Pricing:
   - Launch: $9/month (500,000 messages)
   - Grow: $99/month (5M messages)

#### Configuration
```bash
IEX_CLOUD_API_KEY=your_api_key_here
```

## API Endpoint Reference

### Data Integration Service (Port 8002)

#### Health Check
```
GET /
```

#### Get Asset Information
```
GET /api/v1/asset/{symbol}
```

**Example:**
```bash
curl http://localhost:8002/api/v1/asset/NVDA
```

**Response:**
```json
{
  "symbol": "NVDA",
  "name": "NVIDIA Corporation",
  "exchange": "NASDAQ",
  "asset_type": "stock",
  "sector": "Technology",
  "industry": "Semiconductors",
  "country": "USA",
  "currency": "USD",
  "market_cap": 1250000000000
}
```

#### Get Historical Price Data
```
GET /api/v1/price/{symbol}?timeframe=1D&limit=100
```

**Parameters:**
- `timeframe`: 1m, 5m, 15m, 1h, 4h, 1D, 1W, 1M
- `start_date`: YYYY-MM-DD
- `end_date`: YYYY-MM-DD
- `limit`: Number of bars (max 1000)

**Example:**
```bash
curl "http://localhost:8002/api/v1/price/NVDA?timeframe=1D&limit=30"
```

**Response:**
```json
{
  "symbol": "NVDA",
  "timeframe": "1D",
  "data": [
    {
      "time": "2024-01-15T00:00:00",
      "open": 495.00,
      "high": 505.50,
      "low": 493.25,
      "close": 502.30,
      "volume": 45000000,
      "timeframe": "1D"
    }
  ],
  "count": 30,
  "source": "Alpha Vantage"
}
```

#### Get Latest Price
```
GET /api/v1/price/{symbol}/latest
```

#### Get Fundamentals
```
GET /api/v1/fundamentals/{symbol}?statement_type=income&period=annual
```

**Parameters:**
- `statement_type`: income, balance, cashflow
- `period`: annual, quarterly

#### Search Symbols
```
GET /api/v1/search?query=nvidia&limit=10
```

### Analysis Engine Service (Port 8001)

#### Technical Analysis
```
POST /api/v1/technical/analyze
```

**Request Body:**
```json
{
  "symbol": "NVDA",
  "timeframe": "1D",
  "price_data": [
    {
      "time": "2024-01-15",
      "open": 495.00,
      "high": 505.50,
      "low": 493.25,
      "close": 502.30,
      "volume": 45000000
    }
  ]
}
```

**Response:**
```json
{
  "symbol": "NVDA",
  "timeframe": "1D",
  "indicators": {
    "moving_averages": {
      "sma_20": 485.50,
      "sma_50": 475.30,
      "sma_200": 450.20,
      "trend": "bullish"
    },
    "rsi": {
      "value": 62.5,
      "signal": "neutral"
    },
    "macd": {
      "macd": 5.25,
      "signal": 4.10,
      "histogram": 1.15,
      "crossover": "bullish"
    }
  },
  "patterns": [
    {
      "name": "Bullish Engulfing",
      "type": "bullish",
      "confidence": 0.75,
      "description": "Strong reversal signal"
    }
  ],
  "support_resistance": {
    "support": [
      {
        "level": 490.00,
        "strength": 0.85,
        "touches": 3
      }
    ],
    "resistance": [
      {
        "level": 510.00,
        "strength": 0.80,
        "touches": 2
      }
    ]
  }
}
```

#### Generate Trading Signal
```
POST /api/v1/signals/generate
```

**Request Body:**
```json
{
  "symbol": "NVDA",
  "price_data": [...],
  "timeframe": "1D",
  "current_price": 502.30
}
```

**Response:**
```json
{
  "symbol": "NVDA",
  "signal": {
    "type": "buy",
    "confidence": 78,
    "entry_price": 502.30,
    "stop_loss": 485.00,
    "take_profit_1": 520.00,
    "take_profit_2": 535.00,
    "take_profit_3": 555.00,
    "risk_reward_ratio": 2.5,
    "reasoning": "BUY signal with 78% confidence. Price above key moving averages, MACD bullish crossover, and near strong support.",
    "technical_factors": [
      "Price above 20-day SMA",
      "MACD bullish crossover",
      "RSI neutral zone",
      "Near strong support"
    ]
  }
}
```

#### Fundamental Analysis
```
POST /api/v1/fundamental/analyze
```

## Usage Examples

### Complete Analysis Workflow

#### 1. Python Example
```python
import httpx
import asyncio

async def analyze_stock(symbol: str):
    base_url_data = "http://localhost:8002"
    base_url_analysis = "http://localhost:8001"

    async with httpx.AsyncClient() as client:
        # Get price data
        price_response = await client.get(
            f"{base_url_data}/api/v1/price/{symbol}",
            params={"timeframe": "1D", "limit": 100}
        )
        price_data = price_response.json()

        # Technical analysis
        tech_response = await client.post(
            f"{base_url_analysis}/api/v1/technical/analyze",
            json={
                "symbol": symbol,
                "timeframe": "1D",
                "price_data": price_data["data"]
            }
        )
        tech_analysis = tech_response.json()

        # Generate signal
        signal_response = await client.post(
            f"{base_url_analysis}/api/v1/signals/generate",
            json={
                "symbol": symbol,
                "price_data": price_data["data"],
                "timeframe": "1D"
            }
        )
        signal = signal_response.json()

        return {
            "technical": tech_analysis,
            "signal": signal
        }

# Run analysis
result = asyncio.run(analyze_stock("NVDA"))
print(result)
```

#### 2. JavaScript/Node.js Example
```javascript
const axios = require('axios');

async function analyzeStock(symbol) {
  const dataUrl = 'http://localhost:8002';
  const analysisUrl = 'http://localhost:8001';

  // Get price data
  const priceData = await axios.get(`${dataUrl}/api/v1/price/${symbol}`, {
    params: { timeframe: '1D', limit: 100 }
  });

  // Technical analysis
  const techAnalysis = await axios.post(
    `${analysisUrl}/api/v1/technical/analyze`,
    {
      symbol: symbol,
      timeframe: '1D',
      price_data: priceData.data.data
    }
  );

  // Generate signal
  const signal = await axios.post(
    `${analysisUrl}/api/v1/signals/generate`,
    {
      symbol: symbol,
      price_data: priceData.data.data,
      timeframe: '1D'
    }
  );

  return {
    technical: techAnalysis.data,
    signal: signal.data
  };
}

// Run
analyzeStock('NVDA').then(result => {
  console.log(JSON.stringify(result, null, 2));
});
```

## Rate Limiting

### Internal Rate Limiting
The platform implements rate limiting to protect backend services:

- **Per User:** 100 requests per 15 minutes
- **Per IP:** 1000 requests per hour
- **WebSocket:** 100 messages per minute

### Provider Rate Limits

| Provider | Free Tier | Paid Tier |
|----------|-----------|-----------|
| Alpha Vantage | 25/day, 5/min | 500/day, 75/min |
| Polygon.io | N/A | Unlimited |
| Yahoo Finance | ~2000/hour | N/A |
| IEX Cloud | 50,000 msgs/month | Custom |

### Rate Limit Headers
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1705363200
```

## Error Handling

### Error Response Format
```json
{
  "detail": "Error message",
  "status_code": 400,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common Error Codes

| Code | Description | Solution |
|------|-------------|----------|
| 400 | Bad Request | Check request parameters |
| 401 | Unauthorized | Verify API keys |
| 429 | Rate Limit Exceeded | Wait before retrying |
| 500 | Internal Server Error | Check logs, contact support |
| 503 | Service Unavailable | Provider down, fallback active |

### Retry Logic Example
```python
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10)
)
async def fetch_with_retry(url: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()
```

## Best Practices

1. **Cache Aggressively:** Use provided caching mechanisms
2. **Batch Requests:** Combine multiple queries when possible
3. **Use WebSockets:** For real-time data instead of polling
4. **Handle Fallbacks:** Always prepare for provider failures
5. **Monitor Usage:** Track API quota consumption
6. **Implement Circuit Breakers:** Prevent cascading failures

## Support

For issues or questions:
- GitHub Issues: https://github.com/your-repo/issues
- Documentation: https://docs.your-platform.com
- Email: support@your-platform.com
