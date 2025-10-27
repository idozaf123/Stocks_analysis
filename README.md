# Stock Analysis Platform

A comprehensive stock analysis platform featuring real-time data integration, technical analysis, fundamental analysis, and intelligent trading signals.

## Features

- **Real-Time Data**: Live price updates from major exchanges (NYSE, NASDAQ, LSE, TSE)
- **Technical Analysis**: 15+ indicators, pattern recognition, support/resistance detection
- **Fundamental Analysis**: Financial statements, ratios, industry comparison, scoring
- **Trading Signals**: AI-powered entry/exit points with stop-loss and take-profit levels
- **Modern UI**: Professional dashboard with dark mode, responsive design
- **Multi-Asset Support**: Stocks, ETFs, indices

## Technology Stack

### Frontend
- Next.js 14 (React 18)
- TypeScript
- TradingView Lightweight Charts
- Tailwind CSS + shadcn/ui
- Zustand (state management)

### Backend
- Node.js + Express (API Gateway)
- Python FastAPI (Analysis Engine)
- PostgreSQL (database)
- Redis (caching)
- TA-Lib, pandas-ta (technical analysis)

### APIs
- Alpha Vantage (fundamentals)
- Polygon.io / Yahoo Finance (price data)
- WebSocket for real-time updates

## Project Structure

```
stocks-analysis/
├── frontend/                 # Next.js frontend application
│   ├── src/
│   │   ├── app/             # Next.js app router pages
│   │   ├── components/      # React components
│   │   ├── lib/             # Utilities and helpers
│   │   ├── hooks/           # Custom React hooks
│   │   └── types/           # TypeScript types
│   └── public/              # Static assets
│
├── backend/
│   ├── api-gateway/         # Node.js Express API Gateway
│   │   ├── src/
│   │   │   ├── routes/      # API routes
│   │   │   ├── middleware/  # Auth, rate limiting
│   │   │   ├── services/    # Business logic
│   │   │   └── websocket/   # WebSocket server
│   │   └── tests/
│   │
│   ├── analysis-engine/     # Python FastAPI services
│   │   ├── app/
│   │   │   ├── technical/   # Technical analysis
│   │   │   ├── fundamental/ # Fundamental analysis
│   │   │   ├── signals/     # Trading signals
│   │   │   └── models/      # Data models
│   │   └── tests/
│   │
│   └── data-integration/    # Data aggregation service
│       ├── providers/       # API integrations
│       ├── cache/           # Redis caching
│       └── models/          # Data models
│
├── database/
│   ├── migrations/          # Database migrations
│   └── schema.sql           # Database schema
│
├── scripts/                 # Utility scripts
└── docs/                    # Documentation
```

## Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd stocks-analysis
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. Install frontend dependencies:
```bash
cd frontend
npm install
```

4. Install backend dependencies:
```bash
cd backend/api-gateway
npm install

cd ../analysis-engine
pip install -r requirements.txt

cd ../data-integration
pip install -r requirements.txt
```

5. Set up database:
```bash
psql -U postgres -f database/schema.sql
```

6. Start Redis:
```bash
redis-server
```

7. Run the application:

Terminal 1 (Frontend):
```bash
cd frontend
npm run dev
```

Terminal 2 (API Gateway):
```bash
cd backend/api-gateway
npm run dev
```

Terminal 3 (Analysis Engine):
```bash
cd backend/analysis-engine
uvicorn app.main:app --reload --port 8001
```

Terminal 4 (Data Integration):
```bash
cd backend/data-integration
uvicorn app.main:app --reload --port 8002
```

8. Access the application:
- Frontend: http://localhost:3000
- API Gateway: http://localhost:3001
- Analysis Engine: http://localhost:8001/docs
- Data Integration: http://localhost:8002/docs

## Environment Variables

See `.env.example` for all required environment variables.

## API Documentation

API documentation is available at:
- Analysis Engine: http://localhost:8001/docs
- Data Integration: http://localhost:8002/docs

## Testing

```bash
# Frontend tests
cd frontend
npm test

# Backend tests
cd backend/api-gateway
npm test

cd backend/analysis-engine
pytest

cd backend/data-integration
pytest
```

## Deployment

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for deployment instructions.

## Cost Estimation

### Development
- 8 weeks development time
- Estimated: $24,000 - $48,000

### Monthly Operating
- Basic: ~$235/month (< 100 users)
- Scaled: ~$635/month (1000+ users)

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed breakdown.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions, please open a GitHub issue.
