from app.schemas import PriceBar, TrendTemplateConfig, TrendTemplateResult
from app.services.indicators import (
    closes,
    latest_close,
    max_high,
    min_low,
    rolling_average_volume,
    simple_moving_average,
    sorted_bars,
)


def evaluate_trend_template(
    bars: list[PriceBar], config: TrendTemplateConfig | None = None
) -> TrendTemplateResult:
    cfg = config or TrendTemplateConfig()
    ordered = sorted_bars(bars)
    values = closes(ordered)
    if not values:
        return TrendTemplateResult(passed=False, score=0, checks={}, metrics={})

    close = latest_close(ordered)
    ma50 = simple_moving_average(values, cfg.ma_short)
    ma150 = simple_moving_average(values, cfg.ma_mid)
    ma200 = simple_moving_average(values, cfg.ma_long)
    ma200_prev = (
        simple_moving_average(values[:-21], cfg.ma_long) if len(values) >= cfg.ma_long + 21 else None
    )
    year_high = max_high(ordered, cfg.high_lookback)
    year_low = min_low(ordered, cfg.low_lookback)
    avg_volume = rolling_average_volume(ordered, 50)

    checks = {
        "price_above_min": close >= cfg.min_price,
        "liquid": (avg_volume or 0) >= cfg.min_avg_volume,
        "close_above_50ma": ma50 is not None and close > ma50,
        "close_above_150ma": ma150 is not None and close > ma150,
        "close_above_200ma": ma200 is not None and close > ma200,
        "ma50_above_150ma": ma50 is not None and ma150 is not None and ma50 > ma150,
        "ma150_above_200ma": ma150 is not None and ma200 is not None and ma150 > ma200,
        "ma200_rising": ma200 is not None and ma200_prev is not None and ma200 > ma200_prev,
        "above_year_low": year_low is not None and close >= year_low * (1 + cfg.min_percent_above_low),
        "near_year_high": year_high is not None and close >= year_high * (1 - cfg.max_percent_below_high),
    }
    score = sum(checks.values()) / len(checks)
    metrics = {
        "close": close,
        "ma50": ma50 or 0,
        "ma150": ma150 or 0,
        "ma200": ma200 or 0,
        "year_high": year_high or 0,
        "year_low": year_low or 0,
        "avg_volume_50d": avg_volume or 0,
    }
    return TrendTemplateResult(passed=all(checks.values()), score=round(score, 4), checks=checks, metrics=metrics)
