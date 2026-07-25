from datetime import date

from pydantic import BaseModel

from app.schemas import PriceBar
from app.services.indicators import rolling_average_volume, sorted_bars


class ClimaxBaseSetup(BaseModel):
    symbol: str
    as_of: date
    detected: bool
    climax_date: date | None
    climax_volume_ratio: float | None
    base_start: date | None
    base_days: int
    base_low: float | None
    resistance: float | None
    trigger_price: float | None
    stop_loss: float | None
    breakout_today: bool
    notes: list[str]


def detect_climax_base(
    symbol: str,
    bars: list[PriceBar],
    lookback: int = 90,
    min_base_days: int = 5,
    max_base_days: int = 40,
    volume_multiple: float = 3.0,
    breakout_buffer: float = 0.0025,
) -> ClimaxBaseSetup:
    """Detects: volume-climax bar -> tightening base that holds support -> breakout
    above the base's highest high. The resistance level this returns is the same
    line drawn as "entry" across the reference chart screenshots.
    """
    ordered = sorted_bars(bars)
    if len(ordered) < 30:
        as_of = ordered[-1].date if ordered else date.min
        return _empty(symbol, as_of, ["insufficient_history"])

    window = ordered[-lookback:]
    climax_index = _find_climax_bar(window, volume_multiple)
    if climax_index is None:
        return _empty(symbol, window[-1].date, ["no_volume_climax_found"])

    climax_bar = window[climax_index]
    base = window[climax_index + 1 :]
    base_days = len(base)

    if base_days < min_base_days:
        return _empty(
            symbol,
            window[-1].date,
            ["base_too_young"],
            climax_date=climax_bar.date,
            climax_volume_ratio=_volume_ratio(window, climax_index),
            base_days=base_days,
        )

    # The resistance/entry line is drawn from the base BEFORE today's bar --
    # today is the candidate breakout attempt, not part of the base itself.
    history = base[:-1] if len(base) > 1 else base
    if len(history) < min_base_days:
        return _empty(
            symbol,
            window[-1].date,
            ["base_too_young"],
            climax_date=climax_bar.date,
            climax_volume_ratio=_volume_ratio(window, climax_index),
            base_days=base_days,
        )

    base_window = history[-max_base_days:]
    notes: list[str] = []

    # Support = the lower half of the climax candle's real body; a valid base
    # must not close back below the level the climax buyers defended.
    support = min(climax_bar.low, climax_bar.open + (climax_bar.close - climax_bar.open) * 0.5)
    held_support = all(bar.close >= support for bar in base_window)
    if not held_support:
        notes.append("support_broken_during_base")

    contracting = _is_contracting(base_window)
    if not contracting:
        notes.append("range_not_contracting")

    base_avg_volume = rolling_average_volume(base_window, min(10, len(base_window))) or 0
    dried_up = base_avg_volume <= climax_bar.volume * 0.6
    if not dried_up:
        notes.append("volume_not_drying_up")

    resistance = max(bar.high for bar in base_window)
    base_low = min(bar.low for bar in base_window)
    trigger_price = round(resistance * (1 + breakout_buffer), 2)
    stop_loss = round(max(base_low, climax_bar.low), 2)

    latest = window[-1]
    breakout_today = latest.close >= trigger_price
    detected = held_support and contracting and dried_up

    return ClimaxBaseSetup(
        symbol=symbol,
        as_of=latest.date,
        detected=detected,
        climax_date=climax_bar.date,
        climax_volume_ratio=_volume_ratio(window, climax_index),
        base_start=base_window[0].date if base_window else None,
        base_days=base_days,
        base_low=round(base_low, 2),
        resistance=round(resistance, 2),
        trigger_price=trigger_price,
        stop_loss=stop_loss,
        breakout_today=breakout_today,
        notes=notes,
    )


def _empty(
    symbol: str,
    as_of: date,
    notes: list[str],
    climax_date: date | None = None,
    climax_volume_ratio: float | None = None,
    base_days: int = 0,
) -> ClimaxBaseSetup:
    return ClimaxBaseSetup(
        symbol=symbol,
        as_of=as_of,
        detected=False,
        climax_date=climax_date,
        climax_volume_ratio=climax_volume_ratio,
        base_start=None,
        base_days=base_days,
        base_low=None,
        resistance=None,
        trigger_price=None,
        stop_loss=None,
        breakout_today=False,
        notes=notes,
    )


def _find_climax_bar(window: list[PriceBar], volume_multiple: float) -> int | None:
    """Scans for the highest-conviction volume climax: volume >= N times the prior
    50-bar average, on a bar that closed bullish with real range (not a doji)."""
    best_index = None
    best_ratio = 0.0
    for index in range(20, len(window) - 5):
        prior = window[max(0, index - 50) : index]
        if len(prior) < 20:
            continue
        avg_volume = sum(bar.volume for bar in prior) / len(prior)
        if avg_volume <= 0:
            continue
        bar = window[index]
        ratio = bar.volume / avg_volume
        is_bullish_expansion = bar.close > bar.open and (bar.high - bar.low) > 0
        if ratio >= volume_multiple and is_bullish_expansion and ratio > best_ratio:
            best_ratio = ratio
            best_index = index
    return best_index


def _volume_ratio(window: list[PriceBar], index: int) -> float:
    prior = window[max(0, index - 50) : index]
    avg_volume = sum(bar.volume for bar in prior) / len(prior) if prior else 0
    return round(window[index].volume / avg_volume, 2) if avg_volume else 0.0


def _is_contracting(base_window: list[PriceBar]) -> bool:
    """The back third of the base must trade in a tighter range than the front
    third -- the visual "coiling" seen in every reference screenshot."""
    if len(base_window) < 6:
        return True
    third = max(2, len(base_window) // 3)
    early = base_window[:third]
    late = base_window[-third:]
    early_range = sum((bar.high - bar.low) for bar in early) / len(early)
    late_range = sum((bar.high - bar.low) for bar in late) / len(late)
    return late_range <= early_range * 0.85
