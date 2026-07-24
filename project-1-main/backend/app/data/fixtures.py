from datetime import date, timedelta
from math import sin

from app.schemas import Exchange, FundamentalSnapshot, PriceBar, Symbol


def sample_symbols() -> list[Symbol]:
    return [
        Symbol(ticker="TCS", exchange=Exchange.NSE, name="Tata Consultancy Services", sector="IT"),
        Symbol(ticker="RELIANCE", exchange=Exchange.NSE, name="Reliance Industries", sector="Energy"),
        Symbol(ticker="HDFCBANK", exchange=Exchange.NSE, name="HDFC Bank", sector="Financials"),
        Symbol(ticker="SUNPHARMA", exchange=Exchange.NSE, name="Sun Pharmaceutical", sector="Healthcare"),
    ]


def sample_prices() -> dict[str, list[PriceBar]]:
    return {
        "TCS": _series("TCS", 3250, 1.0018, 230000),
        "RELIANCE": _series("RELIANCE", 2420, 1.0012, 420000),
        "HDFCBANK": _series("HDFCBANK", 1520, 1.0008, 530000),
        "SUNPHARMA": _series("SUNPHARMA", 1180, 1.0022, 310000),
    }


def sample_fundamentals() -> dict[str, FundamentalSnapshot]:
    return {
        "TCS": FundamentalSnapshot(
            symbol="TCS", period_end=date(2026, 3, 31), revenue_growth_yoy=0.12, eps_growth_yoy=0.14, roe=0.42, debt_to_equity=0.08
        ),
        "RELIANCE": FundamentalSnapshot(
            symbol="RELIANCE", period_end=date(2026, 3, 31), revenue_growth_yoy=0.09, eps_growth_yoy=0.11, roe=0.10, debt_to_equity=0.55
        ),
        "HDFCBANK": FundamentalSnapshot(
            symbol="HDFCBANK", period_end=date(2026, 3, 31), revenue_growth_yoy=0.16, eps_growth_yoy=0.18, roe=0.17, debt_to_equity=0.22
        ),
        "SUNPHARMA": FundamentalSnapshot(
            symbol="SUNPHARMA", period_end=date(2026, 3, 31), revenue_growth_yoy=0.19, eps_growth_yoy=0.24, roe=0.19, debt_to_equity=0.12
        ),
    }


def sample_signal_log() -> list[dict]:
    return [
        {"date": date(2026, 1, 21), "symbol": "TCS", "entry_price": 4165.00},
        {"date": date(2026, 1, 21), "symbol": "HDFCBANK", "entry_price": 1740.10},
        {"date": date(2026, 1, 22), "symbol": "SUNPHARMA", "entry_price": 1788.00},
        {"date": date(2026, 1, 22), "symbol": "TCS", "entry_price": 4192.30},
        {"date": date(2026, 1, 23), "symbol": "SUNPHARMA", "entry_price": 1812.50},
    ]


def _series(symbol: str, start_price: float, drift: float, base_volume: int) -> list[PriceBar]:
    start = date(2025, 4, 1)
    bars: list[PriceBar] = []
    price = start_price
    for index in range(300):
        current = start + timedelta(days=index)
        if current.weekday() >= 5:
            continue
        cycle = sin(index / 11) * 0.012
        price = max(10, price * (drift + cycle))
        contraction = 0.025 + abs(sin(index / 17)) * 0.03
        high = price * (1 + contraction / 2)
        low = price * (1 - contraction / 2)
        volume_multiplier = 0.62 if index > 250 else 1 + abs(sin(index / 9)) * 0.4
        bars.append(
            PriceBar(
                symbol=symbol,
                date=current,
                open=round(price * 0.995, 2),
                high=round(high, 2),
                low=round(low, 2),
                close=round(price, 2),
                adjusted_close=round(price, 2),
                volume=int(base_volume * volume_multiplier),
            )
        )
    return bars
