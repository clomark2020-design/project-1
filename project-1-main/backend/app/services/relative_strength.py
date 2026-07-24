from datetime import date

from app.schemas import PriceBar, RelativeStrengthResult
from app.services.indicators import percent_change, sorted_bars


TRADING_DAYS_3M = 63
TRADING_DAYS_6M = 126
TRADING_DAYS_12M = 252


def _return_over(ordered: list[PriceBar], days: int) -> float | None:
    if len(ordered) <= days:
        return None
    return percent_change(ordered[-days - 1].effective_close, ordered[-1].effective_close)


def weighted_return(bars: list[PriceBar]) -> float | None:
    ordered = sorted_bars(bars)
    r3 = _return_over(ordered, TRADING_DAYS_3M)
    r6 = _return_over(ordered, TRADING_DAYS_6M)
    r12 = _return_over(ordered, TRADING_DAYS_12M)
    available = [(r3, 0.5), (r6, 0.3), (r12, 0.2)]
    usable = [(value, weight) for value, weight in available if value is not None]
    if not usable:
        return None
    total_weight = sum(weight for _, weight in usable)
    return sum(value * weight for value, weight in usable) / total_weight


def percentile_rank(value: float, population: list[float]) -> float:
    if not population:
        return 0
    below_or_equal = sum(1 for item in population if item <= value)
    return below_or_equal / len(population)


def rs_score_from_percentile(percentile: float) -> int:
    return max(1, min(99, round(percentile * 99)))


def calculate_rs(
    symbol: str,
    bars_by_symbol: dict[str, list[PriceBar]],
    as_of: date,
    historical_scores: list[int] | None = None,
) -> RelativeStrengthResult:
    returns = {
        ticker: weighted_return(bars)
        for ticker, bars in bars_by_symbol.items()
        if bars and sorted_bars(bars)[-1].date <= as_of
    }
    clean_returns = [value for value in returns.values() if value is not None]
    own_return = returns.get(symbol)
    percentile = percentile_rank(own_return, clean_returns) if own_return is not None else 0
    persistence = 0.0
    if historical_scores:
        persistence = sum(1 for score in historical_scores if score >= 80) / len(historical_scores)
    ordered = sorted_bars(bars_by_symbol.get(symbol, []))
    return RelativeStrengthResult(
        symbol=symbol,
        as_of=as_of,
        return_3m=_return_over(ordered, TRADING_DAYS_3M),
        return_6m=_return_over(ordered, TRADING_DAYS_6M),
        return_12m=_return_over(ordered, TRADING_DAYS_12M),
        weighted_return=own_return,
        percentile=round(percentile, 4),
        rs_score=rs_score_from_percentile(percentile),
        persistence=round(persistence, 4),
    )
