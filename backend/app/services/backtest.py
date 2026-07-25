from app.schemas import BacktestRequest, BacktestResponse, BacktestTrade, ScreenerCandidate


def run_backtest(request: BacktestRequest, historical_candidates: dict[str, list[ScreenerCandidate]]) -> BacktestResponse:
    cash = request.initial_capital
    equity_curve: list[dict[str, float | str]] = []
    trades: list[BacktestTrade] = []

    for day in sorted(historical_candidates):
        candidates = historical_candidates[day][: request.max_positions]
        position_budget = cash / max(1, request.max_positions)
        for candidate in candidates:
            if candidate.rs_score < 70 or candidate.composite_score < 65:
                continue
            risk_amount = cash * request.risk_per_trade
            stop_distance = max(candidate.last_close * 0.08, 0.01)
            quantity = max(1, int(risk_amount / stop_distance))
            entry_value = min(quantity * candidate.last_close, position_budget)
            if entry_value <= cash:
                cash -= entry_value
                trades.append(
                    BacktestTrade(
                        symbol=candidate.symbol,
                        entry_date=request.start,
                        entry_price=candidate.last_close,
                        pnl=0,
                        reason="open_from_scan",
                    )
                )
        equity_curve.append({"date": day, "equity": round(cash, 2)})

    metrics = {
        "ending_cash": round(cash, 2),
        "deployed_capital": round(request.initial_capital - cash, 2),
        "trade_count": float(len(trades)),
        "win_rate": 0.0,
    }
    return BacktestResponse(request=request, equity_curve=equity_curve, trades=trades, metrics=metrics)
