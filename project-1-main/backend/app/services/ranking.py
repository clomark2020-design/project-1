from app.schemas import FundamentalSnapshot, PriceBar, ScreenerCandidate, Symbol
from app.services.relative_strength import calculate_rs
from app.services.sepa import evaluate_trend_template
from app.services.vcp import detect_vcp


def fundamental_score(snapshot: FundamentalSnapshot | None) -> float:
    if snapshot is None:
        return 0.25
    checks = [
        (snapshot.revenue_growth_yoy or 0) >= 0.15,
        (snapshot.eps_growth_yoy or 0) >= 0.20,
        (snapshot.roe or 0) >= 0.15,
        snapshot.debt_to_equity is not None and snapshot.debt_to_equity <= 1.0,
    ]
    return sum(checks) / len(checks)


def rank_candidates(
    symbols: list[Symbol],
    prices: dict[str, list[PriceBar]],
    fundamentals: dict[str, FundamentalSnapshot],
    weights: dict[str, float] | None = None,
) -> list[ScreenerCandidate]:
    active_weights = weights or {"rs": 0.35, "trend": 0.25, "vcp": 0.25, "fundamental": 0.15}
    candidates: list[ScreenerCandidate] = []
    for symbol in symbols:
        bars = prices.get(symbol.ticker, [])
        if not bars:
            continue
        as_of = max(bar.date for bar in bars)
        rs = calculate_rs(symbol.ticker, prices, as_of)
        trend = evaluate_trend_template(bars)
        vcp = detect_vcp(symbol.ticker, bars)
        f_score = fundamental_score(fundamentals.get(symbol.ticker))
        composite = (
            (rs.rs_score / 99) * active_weights["rs"]
            + trend.score * active_weights["trend"]
            + vcp.score * active_weights["vcp"]
            + f_score * active_weights["fundamental"]
        )
        setup = "VCP breakout watch" if vcp.detected and trend.passed else "SEPA candidate"
        candidates.append(
            ScreenerCandidate(
                symbol=symbol.ticker,
                name=symbol.name,
                sector=symbol.sector,
                last_close=bars[-1].effective_close,
                rs_score=rs.rs_score,
                trend_score=trend.score,
                vcp_score=vcp.score,
                fundamental_score=round(f_score, 4),
                composite_score=round(composite * 100, 2),
                setup=setup,
                audit={
                    "trend_passed": trend.passed,
                    "vcp_detected": vcp.detected,
                    "pivot": vcp.pivot,
                    "rs_percentile": rs.percentile,
                    "volume_dry_up": vcp.volume_dry_up,
                    "trend_checks": trend.checks,
                },
            )
        )
    return sorted(candidates, key=lambda item: item.composite_score, reverse=True)
