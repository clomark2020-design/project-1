from app.schemas import PriceBar
from app.services.indicators import sorted_bars


def validate_price_history(bars: list[PriceBar]) -> list[str]:
    issues: list[str] = []
    ordered = sorted_bars(bars)
    seen_dates = set()
    for bar in ordered:
        if bar.date in seen_dates:
            issues.append(f"duplicate_date:{bar.date}")
        seen_dates.add(bar.date)
        if bar.low > bar.high:
            issues.append(f"low_above_high:{bar.date}")
        if not (bar.low <= bar.open <= bar.high):
            issues.append(f"open_outside_range:{bar.date}")
        if not (bar.low <= bar.close <= bar.high):
            issues.append(f"close_outside_range:{bar.date}")
        if bar.volume < 0:
            issues.append(f"negative_volume:{bar.date}")
    return issues
