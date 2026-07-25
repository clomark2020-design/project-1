CREATE TABLE IF NOT EXISTS sectors (
  id BIGSERIAL PRIMARY KEY,
  name TEXT UNIQUE NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS symbols (
  id BIGSERIAL PRIMARY KEY,
  ticker TEXT NOT NULL,
  exchange TEXT NOT NULL CHECK (exchange IN ('NSE', 'BSE')),
  name TEXT NOT NULL,
  sector_id BIGINT REFERENCES sectors(id),
  industry TEXT,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (ticker, exchange)
);

CREATE TABLE IF NOT EXISTS daily_prices (
  id BIGSERIAL PRIMARY KEY,
  symbol_id BIGINT NOT NULL REFERENCES symbols(id),
  trade_date DATE NOT NULL,
  open NUMERIC(18,4) NOT NULL,
  high NUMERIC(18,4) NOT NULL,
  low NUMERIC(18,4) NOT NULL,
  close NUMERIC(18,4) NOT NULL,
  adjusted_close NUMERIC(18,4),
  volume BIGINT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (symbol_id, trade_date),
  CHECK (low <= high),
  CHECK (volume >= 0)
);

CREATE TABLE IF NOT EXISTS corporate_actions (
  id BIGSERIAL PRIMARY KEY,
  symbol_id BIGINT NOT NULL REFERENCES symbols(id),
  action_date DATE NOT NULL,
  action_type TEXT NOT NULL,
  ratio NUMERIC(18,8),
  raw_payload JSONB NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS fundamentals_quarterly (
  id BIGSERIAL PRIMARY KEY,
  symbol_id BIGINT NOT NULL REFERENCES symbols(id),
  period_end DATE NOT NULL,
  revenue_growth_yoy NUMERIC(10,4),
  eps_growth_yoy NUMERIC(10,4),
  roe NUMERIC(10,4),
  debt_to_equity NUMERIC(10,4),
  raw_payload JSONB NOT NULL DEFAULT '{}',
  UNIQUE (symbol_id, period_end)
);

CREATE TABLE IF NOT EXISTS fundamentals_annual (
  id BIGSERIAL PRIMARY KEY,
  symbol_id BIGINT NOT NULL REFERENCES symbols(id),
  fiscal_year INTEGER NOT NULL,
  revenue NUMERIC(20,2),
  net_income NUMERIC(20,2),
  eps NUMERIC(18,4),
  roe NUMERIC(10,4),
  raw_payload JSONB NOT NULL DEFAULT '{}',
  UNIQUE (symbol_id, fiscal_year)
);

CREATE TABLE IF NOT EXISTS ownership (
  id BIGSERIAL PRIMARY KEY,
  symbol_id BIGINT NOT NULL REFERENCES symbols(id),
  period_end DATE NOT NULL,
  promoter_pct NUMERIC(10,4),
  fii_pct NUMERIC(10,4),
  dii_pct NUMERIC(10,4),
  public_pct NUMERIC(10,4),
  UNIQUE (symbol_id, period_end)
);

CREATE TABLE IF NOT EXISTS scans (
  id BIGSERIAL PRIMARY KEY,
  as_of DATE NOT NULL,
  universe TEXT NOT NULL,
  filters JSONB NOT NULL DEFAULT '{}',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS vcp_patterns (
  id BIGSERIAL PRIMARY KEY,
  symbol_id BIGINT NOT NULL REFERENCES symbols(id),
  scan_id BIGINT REFERENCES scans(id),
  as_of DATE NOT NULL,
  detected BOOLEAN NOT NULL,
  score NUMERIC(10,4) NOT NULL,
  pivot NUMERIC(18,4),
  contractions JSONB NOT NULL DEFAULT '[]',
  volume_dry_up BOOLEAN NOT NULL,
  notes JSONB NOT NULL DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS signals (
  id BIGSERIAL PRIMARY KEY,
  symbol_id BIGINT NOT NULL REFERENCES symbols(id),
  scan_id BIGINT REFERENCES scans(id),
  signal_type TEXT NOT NULL,
  as_of DATE NOT NULL,
  score NUMERIC(10,4) NOT NULL,
  payload JSONB NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS backtests (
  id BIGSERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  start_date DATE NOT NULL,
  end_date DATE NOT NULL,
  config JSONB NOT NULL DEFAULT '{}',
  metrics JSONB NOT NULL DEFAULT '{}',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS users (
  id BIGSERIAL PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  role TEXT NOT NULL DEFAULT 'analyst',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS alerts (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT REFERENCES users(id),
  symbol_id BIGINT REFERENCES symbols(id),
  channel TEXT NOT NULL,
  trigger TEXT NOT NULL,
  target TEXT NOT NULL,
  active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS audit_logs (
  id BIGSERIAL PRIMARY KEY,
  actor TEXT NOT NULL,
  action TEXT NOT NULL,
  entity TEXT NOT NULL,
  payload JSONB NOT NULL DEFAULT '{}',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_daily_prices_symbol_date ON daily_prices(symbol_id, trade_date DESC);
CREATE INDEX IF NOT EXISTS idx_signals_as_of ON signals(as_of DESC);
CREATE INDEX IF NOT EXISTS idx_vcp_patterns_as_of ON vcp_patterns(as_of DESC);
