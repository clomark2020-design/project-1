from collections.abc import Iterable

from app.schemas import PriceBar


def sorted_bars(bars: Iterable[PriceBar]) -> list[PriceBar]:
    return sorted(bars, key=lambda bar: bar.date)


def closes(bars: Iterable[PriceBar]) -> list[float]:
    return [bar.effective_close for bar in sorted_bars(bars)]


def simple_moving_average(values: list[float], window: int) -> float | None:
    if window <= 0:
        raise ValueError("window must be positive")
    if len(values) < window:
        return None
    return sum(values[-window:]) / window


def rolling_average_volume(bars: list[PriceBar], window: int) -> float | None:
    ordered = sorted_bars(bars)
    if len(ordered) < window:
        return None
    return sum(bar.volume for bar in ordered[-window:]) / window


def percent_change(start: float, end: float) -> float | None:
    if start <= 0:
        return None
    return (end - start) / start


def max_high(bars: list[PriceBar], window: int) -> float | None:
    ordered = sorted_bars(bars)
    if len(ordered) < window:
        return None
    return max(bar.high for bar in ordered[-window:])


def min_low(bars: list[PriceBar], window: int) -> float | None:
    ordered = sorted_bars(bars)
    if len(ordered) < window:
        return None
    return min(bar.low for bar in ordered[-window:])


def latest_close(bars: list[PriceBar]) -> float:
    ordered = sorted_bars(bars)
    if not ordered:
        raise ValueError("at least one bar is required")
    return ordered[-1].effective_close
