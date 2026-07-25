from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class Exchange(StrEnum):
    NSE = "NSE"
    BSE = "BSE"


class PriceBar(BaseModel):
    symbol: str
    date: date
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)
    volume: int = Field(ge=0)
    adjusted_close: float | None = Field(default=None, gt=0)

    @property
    def effective_close(self) -> float:
        return self.adjusted_close or self.close


class Symbol(BaseModel):
    ticker: str
    exchange: Exchange
    name: str
    sector: str
    industry: str | None = None
    is_active: bool = True


class FundamentalSnapshot(BaseModel):
    symbol: str
    period_end: date
    revenue_growth_yoy: float | None = None
    eps_growth_yoy: float | None = None
    roe: float | None = None
    debt_to_equity: float | None = None


class TrendTemplateConfig(BaseModel):
    min_price: float = 50
    min_avg_volume: int = 100_000
    ma_short: int = 50
    ma_mid: int = 150
    ma_long: int = 200
    high_lookback: int = 252
    low_lookback: int = 252
    min_percent_above_low: float = 0.30
    max_percent_below_high: float = 0.25


class TrendTemplateResult(BaseModel):
    passed: bool
    score: float
    checks: dict[str, bool]
    metrics: dict[str, float]


class RelativeStrengthResult(BaseModel):
    symbol: str
    as_of: date
    return_3m: float | None
    return_6m: float | None
    return_12m: float | None
    weighted_return: float | None
    percentile: float
    rs_score: int = Field(ge=1, le=99)
    persistence: float


class VcpContraction(BaseModel):
    start: date
    end: date
    depth: float
    duration_days: int


class VcpPattern(BaseModel):
    symbol: str
    as_of: date
    detected: bool
    score: float
    pivot: float | None
    contractions: list[VcpContraction]
    volume_dry_up: bool
    notes: list[str] = []


class ScreenerCandidate(BaseModel):
    symbol: str
    name: str
    sector: str
    last_close: float
    rs_score: int
    trend_score: float
    vcp_score: float
    fundamental_score: float
    composite_score: float
    setup: str
    audit: dict[str, float | str | bool | dict[str, bool] | None]


class ScanRequest(BaseModel):
    as_of: date
    min_rs_score: int = Field(default=70, ge=1, le=99)
    require_vcp: bool = False
    sectors: list[str] = []


class ScanResponse(BaseModel):
    as_of: date
    total: int
    candidates: list[ScreenerCandidate]


class BacktestRequest(BaseModel):
    start: date
    end: date
    initial_capital: float = Field(default=1_000_000, gt=0)
    max_positions: int = Field(default=10, gt=0)
    risk_per_trade: float = Field(default=0.01, gt=0, le=0.05)


class BacktestTrade(BaseModel):
    symbol: str
    entry_date: date
    entry_price: float
    exit_date: date | None = None
    exit_price: float | None = None
    pnl: float = 0
    reason: str = "open"


class BacktestResponse(BaseModel):
    request: BacktestRequest
    equity_curve: list[dict[str, float | str]]
    trades: list[BacktestTrade]
    metrics: dict[str, float]


class AlertChannel(StrEnum):
    email = "email"
    telegram = "telegram"
    webhook = "webhook"


class AlertRequest(BaseModel):
    symbol: str
    channel: AlertChannel
    trigger: str
    target: str
    active: bool = True


class AuditEvent(BaseModel):
    at: datetime
    actor: str
    action: str
    entity: str
    payload: dict
