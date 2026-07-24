from datetime import date

from app.schemas import PriceBar, VcpContraction, VcpPattern
from app.services.indicators import rolling_average_volume, sorted_bars


def detect_vcp(symbol: str, bars: list[PriceBar], lookback: int = 90) -> VcpPattern:
    ordered = sorted_bars(bars)
    if len(ordered) < 30:
        as_of = ordered[-1].date if ordered else date.min
        return VcpPattern(
            symbol=symbol,
            as_of=as_of,
            detected=False,
            score=0,
            pivot=None,
            contractions=[],
            volume_dry_up=False,
            notes=["insufficient_history"],
        )

    window = ordered[-lookback:]
    swings = _swing_segments(window)
    contractions = [
        VcpContraction(
            start=segment["start"].date,
            end=segment["end"].date,
            depth=round(segment["depth"], 4),
            duration_days=segment["duration"],
        )
        for segment in swings
        if segment["depth"] >= 0.03
    ]

    declining_depths = all(
        contractions[index].depth > contractions[index + 1].depth
        for index in range(len(contractions) - 1)
    )
    pivot = max((bar.high for bar in window[-20:]), default=None)
    recent_volume = rolling_average_volume(window, min(10, len(window)))
    base_volume = rolling_average_volume(window, min(50, len(window)))
    volume_dry_up = recent_volume is not None and base_volume is not None and recent_volume < base_volume * 0.75
    detected = len(contractions) >= 2 and declining_depths and volume_dry_up and pivot is not None
    score_parts = [
        min(len(contractions) / 3, 1),
        1 if declining_depths else 0,
        1 if volume_dry_up else 0,
        1 if pivot else 0,
    ]
    notes = []
    if not declining_depths:
        notes.append("contractions_not_tightening")
    if not volume_dry_up:
        notes.append("volume_not_drying_up")
    if len(contractions) < 2:
        notes.append("too_few_contractions")

    return VcpPattern(
        symbol=symbol,
        as_of=ordered[-1].date,
        detected=detected,
        score=round(sum(score_parts) / len(score_parts), 4),
        pivot=round(pivot, 2) if pivot else None,
        contractions=contractions[-4:],
        volume_dry_up=volume_dry_up,
        notes=notes,
    )


def _swing_segments(bars: list[PriceBar]) -> list[dict]:
    segments = []
    index = 0
    while index < len(bars) - 5:
        high_bar = max(bars[index : min(index + 20, len(bars))], key=lambda bar: bar.high)
        high_index = bars.index(high_bar)
        if high_index >= len(bars) - 2:
            break
        low_slice = bars[high_index + 1 : min(high_index + 21, len(bars))]
        if not low_slice:
            break
        low_bar = min(low_slice, key=lambda bar: bar.low)
        low_index = bars.index(low_bar)
        depth = (high_bar.high - low_bar.low) / high_bar.high if high_bar.high > 0 else 0
        if low_index > high_index:
            segments.append(
                {
                    "start": high_bar,
                    "end": low_bar,
                    "depth": depth,
                    "duration": max(1, low_index - high_index),
                }
            )
        index = low_index + 1
    return segments
