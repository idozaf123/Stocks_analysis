-- Stock Analysis Platform Database Schema
-- PostgreSQL 15+ with TimescaleDB extension

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "timescaledb";

-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    is_active BOOLEAN DEFAULT true,
    is_verified BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);

-- Stocks/Assets table
CREATE TABLE assets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    exchange VARCHAR(50),
    asset_type VARCHAR(20) DEFAULT 'stock', -- stock, etf, index
    sector VARCHAR(100),
    industry VARCHAR(100),
    country VARCHAR(50),
    currency VARCHAR(10) DEFAULT 'USD',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_assets_symbol ON assets(symbol);
CREATE INDEX idx_assets_sector ON assets(sector);
CREATE INDEX idx_assets_exchange ON assets(exchange);

-- Price data (time-series) - will be converted to hypertable
CREATE TABLE price_data (
    time TIMESTAMP NOT NULL,
    asset_id UUID NOT NULL REFERENCES assets(id),
    open DECIMAL(15, 4),
    high DECIMAL(15, 4),
    low DECIMAL(15, 4),
    close DECIMAL(15, 4),
    volume BIGINT,
    timeframe VARCHAR(10) DEFAULT '1D', -- 1m, 5m, 15m, 1h, 4h, 1D, 1W, 1M
    PRIMARY KEY (time, asset_id, timeframe)
);

-- Convert to TimescaleDB hypertable for efficient time-series queries
SELECT create_hypertable('price_data', 'time');

CREATE INDEX idx_price_data_asset ON price_data(asset_id, time DESC);
CREATE INDEX idx_price_data_timeframe ON price_data(timeframe, time DESC);

-- Financial statements
CREATE TABLE financial_statements (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id UUID NOT NULL REFERENCES assets(id),
    period_end DATE NOT NULL,
    fiscal_year INTEGER NOT NULL,
    fiscal_period VARCHAR(10), -- Q1, Q2, Q3, Q4, FY
    statement_type VARCHAR(20) NOT NULL, -- income, balance, cashflow
    data JSONB NOT NULL, -- Flexible structure for all financial data
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(asset_id, period_end, statement_type)
);

CREATE INDEX idx_financial_statements_asset ON financial_statements(asset_id);
CREATE INDEX idx_financial_statements_period ON financial_statements(period_end DESC);
CREATE INDEX idx_financial_statements_data ON financial_statements USING GIN(data);

-- Financial ratios and metrics
CREATE TABLE financial_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id UUID NOT NULL REFERENCES assets(id),
    period_end DATE NOT NULL,
    metric_name VARCHAR(50) NOT NULL,
    metric_value DECIMAL(20, 6),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(asset_id, period_end, metric_name)
);

CREATE INDEX idx_financial_metrics_asset ON financial_metrics(asset_id, period_end DESC);

-- Technical indicators cache
CREATE TABLE technical_indicators (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id UUID NOT NULL REFERENCES assets(id),
    timeframe VARCHAR(10) NOT NULL,
    indicator_name VARCHAR(50) NOT NULL,
    indicator_data JSONB NOT NULL,
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    UNIQUE(asset_id, timeframe, indicator_name)
);

CREATE INDEX idx_technical_indicators_asset ON technical_indicators(asset_id, timeframe);
CREATE INDEX idx_technical_indicators_expiry ON technical_indicators(expires_at);

-- Trading signals
CREATE TABLE trading_signals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id UUID NOT NULL REFERENCES assets(id),
    signal_type VARCHAR(20) NOT NULL, -- buy, sell, hold
    entry_price DECIMAL(15, 4),
    stop_loss DECIMAL(15, 4),
    take_profit_1 DECIMAL(15, 4),
    take_profit_2 DECIMAL(15, 4),
    take_profit_3 DECIMAL(15, 4),
    confidence_score INTEGER, -- 0-100
    risk_reward_ratio DECIMAL(5, 2),
    reasoning TEXT,
    technical_factors JSONB,
    fundamental_factors JSONB,
    status VARCHAR(20) DEFAULT 'active', -- active, executed, cancelled, expired
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

CREATE INDEX idx_trading_signals_asset ON trading_signals(asset_id, created_at DESC);
CREATE INDEX idx_trading_signals_status ON trading_signals(status);

-- User watchlists
CREATE TABLE watchlists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE watchlist_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    watchlist_id UUID NOT NULL REFERENCES watchlists(id) ON DELETE CASCADE,
    asset_id UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    UNIQUE(watchlist_id, asset_id)
);

CREATE INDEX idx_watchlists_user ON watchlists(user_id);
CREATE INDEX idx_watchlist_items_watchlist ON watchlist_items(watchlist_id);

-- User portfolios
CREATE TABLE portfolios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    initial_capital DECIMAL(15, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE portfolio_positions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    asset_id UUID NOT NULL REFERENCES assets(id),
    quantity DECIMAL(15, 6),
    average_price DECIMAL(15, 4),
    opened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMP,
    status VARCHAR(20) DEFAULT 'open', -- open, closed
    realized_pnl DECIMAL(15, 2),
    notes TEXT
);

CREATE INDEX idx_portfolios_user ON portfolios(user_id);
CREATE INDEX idx_portfolio_positions_portfolio ON portfolio_positions(portfolio_id);

-- Price alerts
CREATE TABLE price_alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    asset_id UUID NOT NULL REFERENCES assets(id),
    alert_type VARCHAR(20) NOT NULL, -- price_above, price_below, price_change_percent
    target_value DECIMAL(15, 4),
    is_active BOOLEAN DEFAULT true,
    triggered_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

CREATE INDEX idx_price_alerts_user ON price_alerts(user_id);
CREATE INDEX idx_price_alerts_asset ON price_alerts(asset_id, is_active);

-- Analysis cache (for expensive computations)
CREATE TABLE analysis_cache (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cache_key VARCHAR(255) UNIQUE NOT NULL,
    cache_data JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL
);

CREATE INDEX idx_analysis_cache_key ON analysis_cache(cache_key);
CREATE INDEX idx_analysis_cache_expiry ON analysis_cache(expires_at);

-- Audit log
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50),
    resource_id UUID,
    details JSONB,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_log_user ON audit_log(user_id, created_at DESC);
CREATE INDEX idx_audit_log_resource ON audit_log(resource_type, resource_id);

-- Functions and triggers

-- Update timestamp trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply update trigger to relevant tables
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_assets_updated_at BEFORE UPDATE ON assets
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_financial_statements_updated_at BEFORE UPDATE ON financial_statements
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_watchlists_updated_at BEFORE UPDATE ON watchlists
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Continuous aggregates for performance (TimescaleDB feature)
-- Daily OHLCV aggregation
CREATE MATERIALIZED VIEW daily_ohlcv
WITH (timescaledb.continuous) AS
SELECT
    time_bucket('1 day', time) AS day,
    asset_id,
    FIRST(open, time) AS open,
    MAX(high) AS high,
    MIN(low) AS low,
    LAST(close, time) AS close,
    SUM(volume) AS volume
FROM price_data
WHERE timeframe = '1D'
GROUP BY day, asset_id;

-- Refresh policy for continuous aggregate
SELECT add_continuous_aggregate_policy('daily_ohlcv',
    start_offset => INTERVAL '3 days',
    end_offset => INTERVAL '1 hour',
    schedule_interval => INTERVAL '1 hour');

-- Sample data for testing
INSERT INTO assets (symbol, name, exchange, asset_type, sector, industry, country)
VALUES
    ('NVDA', 'NVIDIA Corporation', 'NASDAQ', 'stock', 'Technology', 'Semiconductors', 'USA'),
    ('AAPL', 'Apple Inc.', 'NASDAQ', 'stock', 'Technology', 'Consumer Electronics', 'USA'),
    ('MSFT', 'Microsoft Corporation', 'NASDAQ', 'stock', 'Technology', 'Software', 'USA'),
    ('GOOGL', 'Alphabet Inc.', 'NASDAQ', 'stock', 'Technology', 'Internet Services', 'USA'),
    ('TSLA', 'Tesla, Inc.', 'NASDAQ', 'stock', 'Automotive', 'Electric Vehicles', 'USA');

-- Indexes for performance
CREATE INDEX idx_price_data_time_asset ON price_data(time DESC, asset_id);
CREATE INDEX idx_trading_signals_created ON trading_signals(created_at DESC);
CREATE INDEX idx_financial_metrics_name_value ON financial_metrics(metric_name, metric_value);

-- Comments for documentation
COMMENT ON TABLE assets IS 'Master table for all tradeable assets (stocks, ETFs, indices)';
COMMENT ON TABLE price_data IS 'Time-series price data optimized with TimescaleDB';
COMMENT ON TABLE financial_statements IS 'Company financial statements stored as JSONB';
COMMENT ON TABLE trading_signals IS 'AI-generated trading signals with entry/exit points';
COMMENT ON TABLE watchlists IS 'User-created watchlists for tracking assets';
COMMENT ON TABLE portfolios IS 'User portfolios for tracking positions';

-- Grant permissions (adjust as needed)
-- GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO app_user;
