# API Contracts

Base path: `/api`

## Health

`GET /health`

```json
{ "status": "ok" }
```

## Symbols

`GET /symbols`

Returns the active NSE/BSE universe.

## Scan

`POST /scans`

```json
{
  "as_of": "2026-01-23",
  "min_rs_score": 70,
  "require_vcp": false,
  "sectors": []
}
```

Response:

```json
{
  "as_of": "2026-01-23",
  "total": 2,
  "candidates": [
    {
      "symbol": "SUNPHARMA",
      "rs_score": 95,
      "trend_score": 0.9,
      "vcp_score": 0.82,
      "fundamental_score": 1,
      "composite_score": 91.4,
      "audit": {
        "trend_passed": true,
        "vcp_detected": true,
        "pivot": 1840,
        "volume_dry_up": true
      }
    }
  ]
}
```

## Rankings

`GET /rankings?as_of=2026-01-23`

Returns all ranked candidates.

## Buy Signals

`GET /signals?as_of=2026-01-23`

Returns candidates above the signal threshold.

## Stock Detail

`GET /stocks/{symbol}?as_of=2026-01-23`

Returns recent bars, candidate scores, VCP contractions, fundamentals, and audit notes.

## Backtests

`POST /backtests`

```json
{
  "start": "2026-01-01",
  "end": "2026-01-31",
  "initial_capital": 1000000,
  "max_positions": 10,
  "risk_per_trade": 0.01
}
```

## Alerts

`POST /alerts`

```json
{
  "symbol": "SUNPHARMA",
  "channel": "telegram",
  "trigger": "breakout_above_pivot",
  "target": "@desk",
  "active": true
}
```
