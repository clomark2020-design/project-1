from datetime import date

from fastapi import APIRouter, Query

from app.data.fixtures import sample_fundamentals, sample_prices, sample_signal_log, sample_symbols
from app.schemas import AlertRequest, BacktestRequest, BacktestResponse, ScanRequest, ScanResponse
from app.services.alerts import dispatch_alert
from app.services.backtest import run_backtest
from app.services.climax_base import detect_climax_base
from app.services.ranking import rank_candidates
from app.services.replay import replay_scan
from app.services.vcp import detect_vcp
from app.services.watchlist_store import add_symbol, get_watchlist_symbols, remove_symbol

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/symbols")
def symbols():
    return sample_symbols()


@router.post("/scans", response_model=ScanResponse)
def run_scan(request: ScanRequest) -> ScanResponse:
    candidates = replay_scan(request.as_of, sample_symbols(), sample_prices(), sample_fundamentals())
    filtered = [
        candidate
        for candidate in candidates
        if candidate.rs_score >= request.min_rs_score
        and (not request.require_vcp or bool(candidate.audit.get("vcp_detected")))
        and (not request.sectors or candidate.sector in request.sectors)
    ]
    return ScanResponse(as_of=request.as_of, total=len(filtered), candidates=filtered)


@router.get("/rankings")
def rankings(as_of: date = Query(default=date(2026, 1, 23))):
    return replay_scan(as_of, sample_symbols(), sample_prices(), sample_fundamentals())


@router.get("/signals")
def buy_signals(as_of: date = Query(default=date(2026, 1, 23))):
    candidates = replay_scan(as_of, sample_symbols(), sample_prices(), sample_fundamentals())
    return [candidate for candidate in candidates if candidate.composite_score >= 65]


@router.get("/watchlist")
def watchlist(as_of: date = Query(default=date(2026, 1, 23))):
    candidates = replay_scan(as_of, sample_symbols(), sample_prices(), sample_fundamentals())
    tracked = get_watchlist_symbols()
    return [candidate for candidate in candidates if candidate.symbol in tracked]


@router.post("/watchlist/{symbol}")
def watchlist_add(symbol: str):
    tracked = add_symbol(symbol)
    return {"symbol": symbol.upper(), "watchlist": sorted(tracked)}


@router.delete("/watchlist/{symbol}")
def watchlist_remove(symbol: str):
    tracked = remove_symbol(symbol)
    return {"symbol": symbol.upper(), "watchlist": sorted(tracked)}


@router.get("/signal-log")
def signal_log(as_of: date = Query(default=date(2026, 1, 23))):
    prices = sample_prices()
    entries = []
    for row in sample_signal_log():
        bars = [bar for bar in prices.get(row["symbol"], []) if bar.date <= as_of]
        current_price = bars[-1].effective_close if bars else row["entry_price"]
        entries.append(
            {
                "date": row["date"].isoformat(),
                "symbol": row["symbol"],
                "entry_price": row["entry_price"],
                "current_price": current_price,
            }
        )
    return entries


@router.get("/stocks/{symbol}")
def stock_detail(symbol: str, as_of: date = Query(default=date(2026, 1, 23))):
    ticker = symbol.upper()
    prices = sample_prices()
    bars = [bar for bar in prices.get(ticker, []) if bar.date <= as_of]
    candidates = rank_candidates(sample_symbols(), {**prices, ticker: bars}, sample_fundamentals())
    candidate = next((item for item in candidates if item.symbol == ticker), None)
    return {
        "symbol": ticker,
        "bars": bars[-120:],
        "candidate": candidate,
        "vcp": detect_vcp(ticker, bars),
        "climax_base": detect_climax_base(ticker, bars),
        "fundamentals": sample_fundamentals().get(ticker),
    }


@router.get("/climax-setups")
def climax_setups(as_of: date = Query(default=date(2026, 1, 23))):
    """Screens the universe for the volume-climax base breakout pattern and
    returns each symbol's entry (resistance/trigger) and stop-loss levels."""
    prices = sample_prices()
    results = []
    for symbol in sample_symbols():
        bars = [bar for bar in prices.get(symbol.ticker, []) if bar.date <= as_of]
        setup = detect_climax_base(symbol.ticker, bars)
        if setup.detected or setup.climax_date is not None:
            results.append(setup)
    return sorted(results, key=lambda setup: setup.detected, reverse=True)


@router.post("/backtests", response_model=BacktestResponse)
def backtest(request: BacktestRequest) -> BacktestResponse:
    candidates = replay_scan(request.start, sample_symbols(), sample_prices(), sample_fundamentals())
    return run_backtest(request, {request.start.isoformat(): candidates})


@router.post("/alerts")
def create_alert(alert: AlertRequest):
    result = dispatch_alert(alert, f"{alert.symbol} matched trigger {alert.trigger}")
    return {"alert": alert, "dispatch": result}


@router.get("/admin/audit")
def audit_log():
    return [
        {
            "at": "2026-01-23T09:15:00Z",
            "actor": "system",
            "action": "scan.replay",
            "entity": "scan",
            "payload": {"as_of": "2026-01-23", "universe": "sample"},
        }
    ]
