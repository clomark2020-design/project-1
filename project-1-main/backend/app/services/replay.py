from datetime import date

from app.schemas import FundamentalSnapshot, PriceBar, Symbol
from app.services.ranking import rank_candidates


def replay_scan(
    as_of: date,
    symbols: list[Symbol],
    prices: dict[str, list[PriceBar]],
    fundamentals: dict[str, FundamentalSnapshot],
):
    historical_prices = {
        ticker: [bar for bar in bars if bar.date <= as_of]
        for ticker, bars in prices.items()
    }
    return rank_candidates(symbols, historical_prices, fundamentals)
