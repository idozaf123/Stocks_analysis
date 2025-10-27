# NVDA Example Use Case - Complete Walkthrough

This document demonstrates the complete workflow for analyzing NVIDIA (NVDA) stock using the Stock Analysis Platform.

## Scenario Overview

A user wants to analyze NVIDIA (NVDA) to determine if they should buy, sell, or hold the stock. The platform will:
1. Fetch real-time price data
2. Perform comprehensive technical analysis
3. Analyze fundamental metrics
4. Generate trading signals with specific entry/exit points

## Step-by-Step Walkthrough

### Step 1: User Searches for "NVDA"

**Frontend Request:**
```javascript
// User types "NVDA" in search box
const response = await fetch('http://localhost:8002/api/v1/search?query=NVDA&limit=10');
const results = await response.json();
```

**Backend Response:**
```json
{
  "results": [
    {
      "symbol": "NVDA",
      "name": "NVIDIA Corporation",
      "type": "Common Stock",
      "region": "United States",
      "currency": "USD",
      "match_score": 1.0
    }
  ]
}
```

### Step 2: System Fetches Real-Time Data

**Asset Information:**
```javascript
const assetInfo = await fetch('http://localhost:8002/api/v1/asset/NVDA');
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
  "description": "NVIDIA Corporation provides graphics and compute solutions...",
  "website": "https://www.nvidia.com",
  "market_cap": 1250000000000,
  "employees": 29600
}
```

**Latest Price:**
```javascript
const latestPrice = await fetch('http://localhost:8002/api/v1/price/NVDA/latest');
```

**Response:**
```json
{
  "symbol": "NVDA",
  "price": 502.30,
  "change": 12.30,
  "change_percent": 2.51,
  "volume": 45234567,
  "timestamp": "2024-01-15T20:00:00Z",
  "previous_close": 490.00,
  "open": 495.00,
  "high": 505.50,
  "low": 493.25
}
```

**Historical Price Data (100 days):**
```javascript
const priceData = await fetch('http://localhost:8002/api/v1/price/NVDA?timeframe=1D&limit=100');
```

### Step 3: System Performs Technical Analysis

**Request to Analysis Engine:**
```javascript
const technicalAnalysis = await fetch('http://localhost:8001/api/v1/technical/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    symbol: 'NVDA',
    timeframe: '1D',
    price_data: priceData.data.data
  })
});
```

**Technical Analysis Response:**
```json
{
  "symbol": "NVDA",
  "timeframe": "1D",
  "indicators": {
    "moving_averages": {
      "sma_20": 485.50,
      "sma_50": 475.30,
      "sma_200": 450.20,
      "ema_9": 498.75,
      "ema_12": 495.60,
      "ema_26": 488.40,
      "current_price": 502.30,
      "trend": "bullish"
    },
    "rsi": {
      "value": 62.5,
      "signal": "neutral"
    },
    "macd": {
      "macd": 7.20,
      "signal": 5.15,
      "histogram": 2.05,
      "crossover": "bullish"
    },
    "stochastic": {
      "k": 68.3,
      "d": 65.7,
      "signal": "neutral"
    },
    "bollinger_bands": {
      "upper": 510.25,
      "middle": 495.50,
      "lower": 480.75,
      "bandwidth": 6.15,
      "position": "within_bands"
    },
    "atr": {
      "value": 12.50,
      "percentage": 2.49
    },
    "obv": {
      "value": 145000000,
      "trend": "bullish"
    },
    "adx": {
      "value": 32.5,
      "trend_strength": "strong"
    },
    "parabolic_sar": {
      "value": 488.75,
      "signal": "bullish"
    },
    "signals": {
      "overall": "bullish",
      "strength": 75,
      "bullish_count": 8,
      "bearish_count": 2,
      "factors": [
        "Price above SMA(20)",
        "Price above SMA(50)",
        "Price above SMA(200)",
        "MACD bullish crossover",
        "Volume trend is bullish (OBV)",
        "Strong trend strength (ADX: 32.5)",
        "Parabolic SAR bullish",
        "Price above EMA(26)"
      ]
    }
  },
  "patterns": [
    {
      "name": "Bullish Engulfing",
      "type": "bullish",
      "confidence": 0.75,
      "description": "Strong reversal signal",
      "detected_at": "2024-01-15T00:00:00Z"
    },
    {
      "name": "Morning Star",
      "type": "bullish",
      "confidence": 0.70,
      "description": "Strong bullish reversal",
      "detected_at": "2024-01-12T00:00:00Z"
    }
  ],
  "support_resistance": {
    "support": [
      {
        "level": 490.00,
        "type": "support",
        "strength": 0.85,
        "touches": 4,
        "last_touch": "2024-01-14T00:00:00Z"
      },
      {
        "level": 475.00,
        "type": "support",
        "strength": 0.78,
        "touches": 3,
        "last_touch": "2024-01-08T00:00:00Z"
      },
      {
        "level": 465.00,
        "type": "support",
        "strength": 0.72,
        "touches": 3,
        "last_touch": "2024-01-03T00:00:00Z"
      }
    ],
    "resistance": [
      {
        "level": 510.00,
        "type": "resistance",
        "strength": 0.80,
        "touches": 3,
        "last_touch": "2024-01-10T00:00:00Z"
      },
      {
        "level": 525.00,
        "type": "resistance",
        "strength": 0.75,
        "touches": 2,
        "last_touch": "2023-12-28T00:00:00Z"
      }
    ]
  },
  "timestamp": "2024-01-15T20:05:00Z"
}
```

### Step 4: System Generates Trading Signal

**Request:**
```javascript
const signal = await fetch('http://localhost:8001/api/v1/signals/generate', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    symbol: 'NVDA',
    price_data: priceData.data.data,
    timeframe: '1D',
    current_price: 502.30
  })
});
```

**Trading Signal Response:**
```json
{
  "symbol": "NVDA",
  "signal": {
    "type": "buy",
    "confidence": 78,
    "entry_price": 502.30,
    "stop_loss": 485.00,
    "take_profit_1": 528.25,
    "take_profit_2": 545.50,
    "take_profit_3": 571.50,
    "risk_reward_ratio": 2.5,
    "reasoning": "BUY signal detected with 78% confidence. Technical analysis shows 8 bullish indicators. Key factors: Price above 20-day SMA ($485.50); MACD bullish crossover; Strong trend strength (ADX: 32.5); Bullish patterns detected (Bullish Engulfing, Morning Star); Volume trend is bullish (OBV); Price above all major moving averages indicating strong uptrend.",
    "technical_factors": [
      "Price above 20-day SMA ($485.50)",
      "Price above 50-day SMA ($475.30)",
      "Price above 200-day SMA ($450.20)",
      "MACD bullish crossover",
      "Strong trend strength (ADX: 32.5)",
      "Volume trend is bullish (OBV)",
      "Bullish pattern: Bullish Engulfing",
      "Bullish pattern: Morning Star",
      "Parabolic SAR bullish",
      "Near strong support at $490.00"
    ],
    "timestamp": "2024-01-15T20:05:30Z"
  },
  "chart_annotations": {
    "entry": 502.30,
    "stop_loss": 485.00,
    "take_profit_levels": [528.25, 545.50, 571.50],
    "support_levels": [490.00, 475.00, 465.00],
    "resistance_levels": [510.00, 525.00],
    "moving_averages": {
      "sma_20": 485.50,
      "sma_50": 475.30,
      "sma_200": 450.20
    }
  }
}
```

### Step 5: System Fetches Fundamental Data

**Request:**
```javascript
const fundamentals = await fetch('http://localhost:8002/api/v1/fundamentals/NVDA?statement_type=income&period=annual');
```

**Response (Sample):**
```json
{
  "symbol": "NVDA",
  "statement_type": "income",
  "period": "annual",
  "statements": [
    {
      "period_end": "2024-01-28",
      "fiscal_year": 2024,
      "fiscal_period": "FY",
      "data": {
        "totalRevenue": 60922000000,
        "costOfRevenue": 16621000000,
        "grossProfit": 44301000000,
        "operatingIncome": 32972000000,
        "netIncome": 29760000000,
        "ebitda": 34185000000
      }
    },
    {
      "period_end": "2023-01-29",
      "fiscal_year": 2023,
      "fiscal_period": "FY",
      "data": {
        "totalRevenue": 26974000000,
        "costOfRevenue": 9618000000,
        "grossProfit": 17356000000,
        "operatingIncome": 4224000000,
        "netIncome": 4368000000,
        "ebitda": 5335000000
      }
    }
  ],
  "source": "Alpha Vantage"
}
```

### Step 6: System Performs Fundamental Analysis

**Request:**
```javascript
const fundamentalAnalysis = await fetch('http://localhost:8001/api/v1/fundamental/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    symbol: 'NVDA',
    financial_data: {
      revenue: 60922000000,
      netIncome: 29760000000,
      operatingIncome: 32972000000,
      totalAssets: 65728000000,
      shareholdersEquity: 42983000000,
      currentAssets: 42194000000,
      currentLiabilities: 15509000000,
      totalDebt: 9703000000,
      cash: 25984000000,
      marketCap: 1250000000000,
      price: 502.30,
      sharesOutstanding: 2487000000,
      eps: 11.93,
      revenuePrevious: 26974000000,
      netIncomePrevious: 4368000000,
      epsPrevious: 1.75
    }
  })
});
```

**Fundamental Analysis Response:**
```json
{
  "symbol": "NVDA",
  "ratios": {
    "profitability": {
      "roe": 69.2,
      "roa": 45.3,
      "net_margin": 48.8,
      "operating_margin": 54.1,
      "roic": 65.8,
      "gross_margin": 72.7
    },
    "valuation": {
      "pe_ratio": 42.1,
      "forward_pe": 35.5,
      "peg_ratio": 0.31,
      "pb_ratio": 29.1,
      "ps_ratio": 20.5,
      "ev_ebitda": 36.4
    },
    "liquidity": {
      "current_ratio": 2.72,
      "quick_ratio": 2.54,
      "cash_ratio": 1.68
    },
    "leverage": {
      "debt_to_equity": 0.23,
      "debt_to_assets": 0.15,
      "interest_coverage": 82.5,
      "equity_multiplier": 1.53
    },
    "efficiency": {
      "asset_turnover": 0.93,
      "inventory_turnover": 8.5,
      "receivables_turnover": 5.2,
      "days_sales_outstanding": 70.2
    },
    "growth": {
      "revenue_growth": 125.9,
      "earnings_growth": 581.3,
      "eps_growth": 581.7
    }
  },
  "score": 85,
  "grade": "A",
  "strengths": [
    "Strong profitability metrics with excellent margins",
    "Conservative debt levels with manageable leverage",
    "Strong liquidity position with solid cash reserves",
    "Strong growth trajectory across key metrics"
  ],
  "weaknesses": [
    "Potentially overvalued relative to fundamentals"
  ],
  "recommendation": "strong_buy",
  "timestamp": "2024-01-15T20:06:00Z"
}
```

## Step 7: Display Results to User

### Dashboard Display

**Stock Overview Card:**
```
NVIDIA Corporation (NVDA)
$502.30 USD  ▲ +$12.30 (+2.51%)
Volume: 45.2M | Market Cap: $1.25T
```

**Trading Signal Card:**
```
🟢 BUY SIGNAL
Confidence: 78%

Entry Price: $502.30
Stop Loss: $485.00 (-3.45%)
Take Profit Targets:
  TP1: $528.25 (+5.17%) - Risk/Reward: 1.5:1
  TP2: $545.50 (+8.60%) - Risk/Reward: 2.5:1 ⭐
  TP3: $571.50 (+13.78%) - Risk/Reward: 4.0:1

Position Size Calculator:
Risk per share: $17.30
For 1% account risk ($1,000): 57 shares
```

**Technical Analysis Summary:**
```
Trend: BULLISH (75% strength)
✓ Price above all major moving averages
✓ MACD bullish crossover detected
✓ Strong volume trend (OBV bullish)
✓ ADX showing strong trend (32.5)
✓ RSI neutral zone (62.5) - room to run
✓ 2 bullish patterns detected
⚠ Approaching resistance at $510.00

Key Levels:
Support: $490 (Strong) | $475 | $465
Resistance: $510 | $525
```

**Fundamental Analysis Summary:**
```
Fundamental Score: 85/100 (Grade A)
Recommendation: STRONG BUY

Highlights:
✓ Exceptional profitability (Net Margin: 48.8%)
✓ 126% revenue growth YoY
✓ 581% earnings growth YoY
✓ Strong balance sheet (Current Ratio: 2.72)
✓ Conservative debt levels (D/E: 0.23)
✓ PEG ratio of 0.31 suggests undervalued relative to growth

P/E Ratio: 42.1 (Premium valuation)
ROE: 69.2% (Excellent)
Debt-to-Equity: 0.23 (Very Low)
```

**Candlestick Chart Display:**
Shows daily candles with:
- 20, 50, 200-day SMAs plotted
- Horizontal lines at support/resistance levels
- Entry point marker at $502.30
- Stop loss line at $485.00 (red)
- TP levels at $528.25, $545.50, $571.50 (green)
- Volume bars at bottom
- RSI indicator below chart

**Indicator Panel:**
```
RSI(14): 62.5 ━━━━━━━●━━━━━━ [Neutral]
MACD: 7.20 (Signal: 5.15) [Bullish Crossover] ↗
BB: Price within bands (Mid: $495.50)
ATR: $12.50 (2.49%)
```

## Complete Analysis Summary

### Trade Recommendation for NVDA

**Action:** BUY
**Entry:** $502.30
**Stop Loss:** $485.00
**Take Profit:** $545.50 (primary target)
**Risk/Reward:** 2.5:1

**Reasoning:**
NVIDIA presents a compelling buy opportunity based on both technical and fundamental analysis. The stock shows strong bullish momentum with price trading above all key moving averages and a recent MACD bullish crossover. Multiple bullish candlestick patterns have formed, and volume trends confirm buyer strength.

Fundamentally, NVIDIA is firing on all cylinders with 126% revenue growth and 581% earnings growth year-over-year, driven by AI chip demand. The company maintains strong profitability with a 48.8% net margin and conservative leverage with a debt-to-equity ratio of just 0.23. The PEG ratio of 0.31 suggests the stock is still undervalued relative to its exceptional growth rate, despite the premium P/E ratio of 42.1.

**Risk Management:**
- Maximum loss per share: $17.30 (3.45%)
- Recommended position sizing: Risk only 1-2% of portfolio
- Strong support level at $490.00 provides cushion
- Exit strategy clearly defined with multiple take-profit levels

**Catalysts:**
- AI/ML market growth
- Data center GPU demand
- Strong Q4 earnings expected
- Gaming segment recovery

**Risks to Consider:**
- High valuation (P/E 42.1)
- Approaching resistance at $510
- Market volatility
- Sector rotation risks

## API Usage Summary

This complete analysis required:
1. **Search API** - 1 call
2. **Asset Info API** - 1 call
3. **Latest Price API** - 1 call
4. **Historical Price API** - 1 call
5. **Technical Analysis API** - 1 call
6. **Signal Generation API** - 1 call
7. **Fundamentals API** - 1 call
8. **Fundamental Analysis API** - 1 call

**Total API Calls:** 8 calls
**Cache Hits:** ~60% (after first request)
**Response Time:** ~2-3 seconds (first load), ~500ms (cached)

## Code Example: Complete NVDA Analysis

```python
import httpx
import asyncio
import json

async def analyze_nvda():
    """Complete NVDA analysis workflow"""

    data_url = "http://localhost:8002"
    analysis_url = "http://localhost:8001"
    symbol = "NVDA"

    async with httpx.AsyncClient() as client:
        print(f"Analyzing {symbol}...")

        # 1. Get asset info
        asset_info = await client.get(f"{data_url}/api/v1/asset/{symbol}")
        print(f"\n1. Company: {asset_info.json()['name']}")
        print(f"   Sector: {asset_info.json()['sector']}")

        # 2. Get latest price
        latest_price = await client.get(f"{data_url}/api/v1/price/{symbol}/latest")
        price_data = latest_price.json()
        print(f"\n2. Current Price: ${price_data['price']:.2f}")
        print(f"   Change: ${price_data['change']:.2f} ({price_data['change_percent']:.2f}%)")

        # 3. Get historical data
        hist_data = await client.get(
            f"{data_url}/api/v1/price/{symbol}",
            params={"timeframe": "1D", "limit": 100}
        )
        historical = hist_data.json()

        # 4. Technical analysis
        tech_analysis = await client.post(
            f"{analysis_url}/api/v1/technical/analyze",
            json={
                "symbol": symbol,
                "timeframe": "1D",
                "price_data": historical['data']
            }
        )
        tech = tech_analysis.json()
        print(f"\n3. Technical Analysis:")
        print(f"   Trend: {tech['indicators']['moving_averages']['trend'].upper()}")
        print(f"   RSI: {tech['indicators']['rsi']['value']:.1f}")
        print(f"   MACD Crossover: {tech['indicators']['macd']['crossover']}")

        # 5. Generate trading signal
        signal_resp = await client.post(
            f"{analysis_url}/api/v1/signals/generate",
            json={
                "symbol": symbol,
                "price_data": historical['data'],
                "timeframe": "1D",
                "current_price": price_data['price']
            }
        )
        signal = signal_resp.json()['signal']
        print(f"\n4. Trading Signal:")
        print(f"   Type: {signal['type'].upper()}")
        print(f"   Confidence: {signal['confidence']}%")
        print(f"   Entry: ${signal['entry_price']:.2f}")
        print(f"   Stop Loss: ${signal['stop_loss']:.2f}")
        print(f"   Take Profit: ${signal['take_profit_1']:.2f}")
        print(f"   Risk/Reward: {signal['risk_reward_ratio']:.1f}:1")
        print(f"\n   Reasoning: {signal['reasoning'][:200]}...")

        return {
            "asset": asset_info.json(),
            "price": price_data,
            "technical": tech,
            "signal": signal
        }

# Run analysis
result = asyncio.run(analyze_nvda())
print("\n" + "="*50)
print("Analysis complete!")
```

This example demonstrates the complete workflow and how all the components work together to provide comprehensive stock analysis with actionable trading signals.
